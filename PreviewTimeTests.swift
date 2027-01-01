import Foundation
import Localization
import LoomApp
import TelegramCore
import XCTest
@testable import ChatModeTypes

final class PreviewTimeTests: XCTestCase {
    func testTimeOfTwoHundredLines() throws {
        let root = (0 ..< 6).reduce(URL(fileURLWithPath: #filePath)) { url, _ in url.deletingLastPathComponent() }
        let data = try Data(contentsOf: root.appendingPathComponent("Telegram-Mac/en.lproj/Localizable.strings"))
        let strings = try XCTUnwrap(PropertyListSerialization.propertyList(from: data, format: nil) as? [String: String])
        MessageTextTestFixtures.applyStrings(strings.map { .string(key: $0.key, value: $0.value) })
        let me = MessageTextTestFixtures.user(id: 1, firstName: "Alex"), ada = MessageTextTestFixtures.user(id: 2, firstName: "Ada"), bob = MessageTextTestFixtures.user(id: 3, firstName: "Bob")
        let group = TelegramGroup(id: EnginePeer.Id(namespace: Namespaces.Peer.CloudGroup, id: ._internalFromInt64Value(4)), title: "Rowers", photo: [], participantCount: 2, role: .member, membership: .Member, flags: [], defaultBannedRights: nil, migrationReference: nil, creationDate: 0, version: 0)
        var peers = EngineSimpleDictionary<EnginePeer.Id, EngineRawPeer>()
        for peer in [me, ada, bob, group] as [EngineRawPeer] { peers[peer.id] = peer }
        let ada1: [String: Value] = ["author": .string("Ada"), "byAccount": .bool(false)]
        let cases: [(String, TelegramMediaActionType, String?, [String: Value])] = [
            ("screenshot", .historyScreenshot, "screenshot", ada1),
            ("timer", .messageAutoremoveTimeoutUpdated(period: 86400, autoSettingSource: nil), "timer", ["seconds": .int(86400), "hasAuthor": true, "global": false, "group": true, "channel": false]),
            ("pinned", .pinnedMessageUpdated, "pinned", ["text": "", "restricted": .null]),
            ("call started", .groupPhoneCall(callId: 1, accessHash: 1, scheduleDate: nil, duration: nil), "groupCall", ["channel": false, "seconds": .null, "date": .null]),
            ("giveaway", .giveawayLaunched(stars: 500), "giveawayStarted", ["stars": .int(500)]),
            ("boosts", .boostsApplied(boosts: 3), "boostsApplied", ["count": .int(3), "sender": "Ada"]),
            ("paid refund", .paidMessagesRefunded(count: 1, stars: 10), "paidMessage", ["refund": true, "stars": .int(10)]),
            ("managed bot", .managedBotCreated(botId: bob.id), "managedBot", ["bot": "Bob"]),
            ("title (document today)", .titleUpdated(title: "Crew"), "title", ["channel": false, "title": "Crew"]),
            ("photo (document today)", .photoUpdated(image: nil), "photo", ["channel": false, "hasImage": false, "hasVideo": false]),
            ("members (document today)", .addedMembers(peerIds: [bob.id]), nil, [:]),
        ]
        func best(_ body: () -> Void) -> Int {
            body()
            return (0 ..< 15).map { _ in
                let start = DispatchTime.now().uptimeNanoseconds
                for _ in 0 ..< 200 { body() }
                return Int(DispatchTime.now().uptimeNanoseconds - start) / 1000
            }.min() ?? 0
        }
        for (name, action, handler, facts) in cases {
            let message = MessageTextTestFixtures.message(peerId: group.id, flags: [.Incoming], author: ada, media: [TelegramMediaAction(action: action)], peers: peers)
            let line = best { _ = chatListPreviewText(accountPeerId: me.id, for: message) }
            let all = ada1.merging(["peer": "Rowers"]) { $1 }.merging(facts) { $1 }
            let document = handler.map { handler in best { _ = ChatServicePresentation.text(handler, all) } } ?? 0
            let text = handler.flatMap { ChatServicePresentation.text($0, all) } ?? ""
            print("TIME \(name): 200 lines \(line) us | document alone \(document) us | \(chatListPreviewText(accountPeerId: me.id, for: message).text) | \(text)")
        }
        let words = MessageTextTestFixtures.message(peerId: group.id, flags: [.Incoming], author: ada, text: "See you at the boathouse at seven, bring the long oars", peers: peers)
        print("TIME words: 200 lines \(best { _ = chatListPreviewText(accountPeerId: me.id, for: words) }) us")
    }
}
