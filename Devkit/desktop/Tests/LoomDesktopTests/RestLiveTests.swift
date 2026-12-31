@testable import LoomDesktop
@testable import LoomRenderer
import LoomCompiler
@testable import LoomCore
@testable import LoomNavigation
@_spi(LoomDesktop) import LoomUI
import XCTest

final class RestLiveTests: OpenStageTestCase {
    private final class Player: LoomNativePlaybackControl, LoomHostProvider {
        let field = LoomHostView(frame: .zero)
        var nativeHost: LoomHost { field }
        var playsInBackgroundWindow = false
        var changes: [Bool] = []
        var followsAncestorOpacity = false
        func update(_ element: Element, theme: LoomTheme, animated: Bool) {}
        func setPlayable(_ playable: Bool) { changes.append(playable) }
    }

    private var made: [String: Player] = [:]
    private var shown: LoomViewWindow!

    override func setUp() {
        super.setUp()
        prepareDesktopText()
        hold(Desktop.drawsFrames, true) { Desktop.drawsFrames = $0 }
    }

    private func show(_ source: String) throws -> LoomView {
        shown = LoomViewWindow(size: CGSize(width: 400, height: 400))
        shown.isKeyWindow = true
        let view = LoomView(document: try LoomCompiler.compile(source), frame: CGRect(x: 0, y: 0, width: 300, height: 200), media: { [unowned self] element, _ in
            let player = Player()
            made[element.style.image] = player
            return player
        }, trust: .app)
        shown.root.addSubview(view)
        stage = try DesktopStage(shown, title: "Loom")
        stage.show()
        stage.arrange(in: CGSize(width: 400, height: 400), scale: 1, time: 0)
        view.updateNow()
        draw()
        return view
    }

    private func draw() { for _ in 0..<3 { frame(400, 400, 1, LoomHostClock.now) } }

    private func overlay(_ frame: CGRect) -> LoomPresentationHost {
        let host = LoomPresentationHost(frame: frame)
        shown.root.addSubview(host)
        return host
    }

    func testPlayer() throws {
        for top in [0, 60, 500] {
            made = [:]
            let view = try show("ZStack(alignment: .topLeading) { ZStack { Media(\"clip\").frame(width: 40, height: 40) }.frame(width: 40, height: 40).margin(top: \(top)).id(\"row\") }.frame(width: 100, height: 100, alignment: .topLeading)")
            let player = try XCTUnwrap(made["clip"]), host = overlay(CGRect(x: 0, y: 200, width: 40, height: 40))
            print("PLACE player \(top) page \(player.changes)")
            view.setPresentationHosts([(try XCTUnwrap(view.element(id: "row")), host)])
            draw()
            print("PLACE player \(top) presented \(player.changes) in host \(player.field.superview === host) host presents \(host.presented != nil) key \(shown.isKeyWindow)")
            shown.isKeyWindow = false
            draw()
            print("PLACE player \(top) other window \(player.changes)")
            shown.isKeyWindow = true
            draw()
            host.isHidden = true
            view.updateNow()
            draw()
            print("PLACE player \(top) hidden host \(player.changes)")
        }
    }

    func testFade() throws {
        let view = try show("state shown = 1\nVStack(spacing: 0) { VStack(spacing: 0) { Media(\"view\").frame(width: 10, height: 10) Media(\"own\").frame(width: 10, height: 10) }.opacity(shown).animation(duration: 0.2, curve: \"easeOut\") }.opacity(shown == 1 ? 1 : 0.5)")
        let followed = try XCTUnwrap(made["view"]), own = try XCTUnwrap(made["own"])
        followed.followsAncestorOpacity = true
        view.updateNow()
        draw()
        let fields = [followed.field, own.field]
        view.set("shown", .double(0))
        view.updateNow()
        print("PLACE fade set \(fields.map(\.alphaValue)) shown \(fields.map(\.shownOpacity)) \(fields.map(\.isFading))")
        for _ in 0..<5 { usleep(60_000); frame(400, 400, 1, LoomHostClock.now); print("PLACE fade step \(fields.map(\.alphaValue)) shown \(fields.map(\.shownOpacity)) \(fields.map(\.isFading))") }
        view.set("shown", .double(0.5))
        view.updateNow()
        print("PLACE fade half \(fields.map(\.alphaValue))")
    }
}
