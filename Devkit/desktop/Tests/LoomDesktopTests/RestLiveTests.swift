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
        func update(_ element: Element, theme: LoomTheme, animated: Bool) {}
        func setPlayable(_ playable: Bool) { changes.append(playable) }
    }

    private var made: [String: Player] = [:]
    private var window: LoomViewWindow!

    override func setUp() {
        super.setUp()
        prepareDesktopText()
        hold(Desktop.drawsFrames, true) { Desktop.drawsFrames = $0 }
    }

    private func show(_ source: String) throws -> LoomView {
        window = LoomViewWindow(size: CGSize(width: 400, height: 400))
        window.isKeyWindow = true
        let view = LoomView(document: try LoomCompiler.compile(source), frame: CGRect(x: 0, y: 0, width: 300, height: 200), media: { [unowned self] element, _ in
            let player = Player()
            made[element.style.image] = player
            return player
        }, trust: .app)
        window.root.addSubview(view)
        stage = try DesktopStage(window, title: "Loom")
        stage.show()
        stage.arrange(in: CGSize(width: 400, height: 400), scale: 1, time: 0)
        view.updateNow()
        draw()
        return view
    }

    private func draw() { for _ in 0..<3 { frame(400, 400, 1, LoomHostClock.now) } }

    private func overlay(_ frame: CGRect) -> LoomPresentationHost {
        let host = LoomPresentationHost(frame: frame)
        window.root.addSubview(host)
        return host
    }

    func testNested() throws {
        let view = try show("ZStack(alignment: .topLeading) { ZStack(alignment: .topLeading) { ZStack(alignment: .topLeading) { Media(\"in\").frame(width: 50, height: 30) }.id(\"content\").margin(leading: 20, top: 30) }.frame(width: 200, height: 120).id(\"container\") }.fillWidth().fillHeight()")
        let container = try XCTUnwrap(view.element(id: "container")), content = try XCTUnwrap(view.element(id: "content"))
        let host = overlay(CGRect(x: 0, y: 200, width: 200, height: 120)), inner = overlay(CGRect(x: 0, y: 330, width: 100, height: 60))
        view.setPresentationHosts([(container, host), (content, inner)])
        for step in ["set", "drawn"] {
            let field = try XCTUnwrap(made["in"]).field
            print("PLACE nested \(step): in host \(field.superview === host) in inner \(field.superview === inner) unprojected \(String(describing: view.unprojectedFrame(of: content))) inner presents \(inner.presented != nil)")
            draw()
        }
    }

    func testScrolledRow() throws {
        let view = try show("ScrollView { VStack(alignment: .leading, spacing: 0) { for i in range(0, 10) key i { ZStack(alignment: .topLeading) { Media(\"m\" + str(i)).frame(width: 20, height: 10).margin(leading: 5, top: 3) }.frame(width: 100, height: 40, alignment: .topLeading).id(\"row\" + str(i)) } } }.frame(width: 100, height: 200).id(\"list\")")
        let row = try XCTUnwrap(view.element(id: "row1")), list = try XCTUnwrap(view.element(id: "list")), host = overlay(CGRect(x: 200, y: 200, width: 100, height: 40))
        view.setPresentationHosts([(row, host)])
        view.scroll(list, by: 60)
        draw()
        let field = try XCTUnwrap(made["m1"]).field
        print("PLACE row: in host \(field.superview === host) frame \(field.frame) unprojected \(String(describing: view.unprojectedFrame(of: row))) other \(String(describing: made["m3"]?.field.frame)) offset \(list.scrollOffset.y)")
        view.setPresentationHosts([])
        draw()
        print("PLACE row back: in view \(field.superview === view) frame \(field.frame)")
    }

    func testPlayer() throws {
        let view = try show("ZStack(alignment: .topLeading) { ZStack { Media(\"clip\").frame(width: 40, height: 40) }.frame(width: 40, height: 40).margin(top: 500).id(\"row\") }.frame(width: 100, height: 100, alignment: .topLeading)")
        let player = try XCTUnwrap(made["clip"]), host = overlay(CGRect(x: 0, y: 200, width: 40, height: 40))
        print("PLACE player off page \(player.changes)")
        view.setPresentationHosts([(try XCTUnwrap(view.element(id: "row")), host)])
        draw()
        print("PLACE player presented \(player.changes) in host \(player.field.superview === host)")
        window.isKeyWindow = false
        draw()
        print("PLACE player other window \(player.changes)")
        window.isKeyWindow = true
        host.isHidden = true
        view.updateNow()
        draw()
        print("PLACE player hidden host \(player.changes)")
    }

    func testFade() throws {
        let view = try show("state shown = 1\nVStack(spacing: 0) { VStack(spacing: 0) { Media(\"view\").frame(width: 10, height: 10) }.opacity(shown).animation(duration: 0.2, curve: \"easeOut\") }.opacity(shown == 1 ? 1 : 0.5)")
        let field = try XCTUnwrap(made["view"]).field
        print("PLACE fade open \(field.alphaValue) \(field.isFading)")
        view.set("shown", .double(0))
        view.updateNow()
        print("PLACE fade set \(field.alphaValue) shown \(field.shownOpacity) \(field.isFading)")
        for _ in 0..<4 { usleep(60_000); frame(400, 400, 1, LoomHostClock.now); print("PLACE fade step \(field.alphaValue) shown \(field.shownOpacity) mounted \(field.superview === view)") }
    }
}
