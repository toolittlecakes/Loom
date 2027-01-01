import Foundation
import Localization
import LoomApp
import TelegramCore
import XCTest
@testable import ChatModeTypes

final class PreviewLinesTests: XCTestCase {
    func testPrintTheLines() throws {
        let root = (0 ..< 6).reduce(URL(fileURLWithPath: #filePath)) { url, _ in url.deletingLastPathComponent() }
        let data = try Data(contentsOf: root.appendingPathComponent("Telegram-Mac/en.lproj/Localizable.strings"))
        let strings = try XCTUnwrap(PropertyListSerialization.propertyList(from: data, format: nil) as? [String: String])
        MessageTextTestFixtures.applyStrings(strings.map { .string(key: $0.key, value: $0.value) })
        let picture = TelegramMediaFile(fileId: EngineMedia.Id(namespace: 0, id: 1), partialReference: nil, resource: LocalFileMediaResource(fileId: 1), previewRepresentations: [], videoThumbnails: [], immediateThumbnailData: nil, mimeType: "application/x-tgsticker", size: 10, attributes: [], alternativeRepresentations: [])
        func best(_ body: () -> Void) -> Int {
            body()
            return (0 ..< 8).map { _ in
                let start = DispatchTime.now().uptimeNanoseconds
                for _ in 0 ..< 200 { body() }
                return Int(DispatchTime.now().uptimeNanoseconds - start) / 1000
            }.min() ?? 0
        }
        for (n, name) in ["Ada", "**[a](b)**", "{{0}} {{1}}", "%1$@ [x]", "שלום"].enumerated() {
            let me = MessageTextTestFixtures.user(id: 1, firstName: "Alex"), ada = MessageTextTestFixtures.user(id: 2, firstName: name), bob = MessageTextTestFixtures.user(id: 3, firstName: "Bob " + name)
            let group = TelegramGroup(id: EnginePeer.Id(namespace: Namespaces.Peer.CloudGroup, id: ._internalFromInt64Value(4)), title: "Crew " + name, photo: [], participantCount: 2, role: .member, membership: .Member, flags: [], defaultBannedRights: nil, migrationReference: nil, creationDate: 0, version: 0)
            var peers = EngineSimpleDictionary<EnginePeer.Id, EngineRawPeer>()
            for peer in [me, ada, bob, group] as [EngineRawPeer] { peers[peer.id] = peer }
            let unique = StarGift.UniqueGift(id: 1, giftId: 1, title: "Gift " + name, number: 12, slug: "G-12", owner: .name("Ada"), attributes: [], availability: .init(issued: 1, total: 100), giftAddress: nil, resellAmounts: nil, resellForTonOnly: false, releasedBy: nil, valueAmount: nil, valueCurrency: nil, valueUsdAmount: nil, flags: [], themePeerId: nil, peerColor: nil, hostPeerId: nil, minOfferStars: nil, craftChancePermille: nil)
            let plain = StarGift.Gift(id: 1, title: "Gift", file: picture, price: 100, convertStars: 50, availability: nil, soldOut: nil, flags: [], upgradeStars: nil, releasedBy: nil, perUserLimit: nil, lockedUntilDate: nil, auctionSlug: nil, auctionGiftsPerRound: nil, auctionStartDate: nil, upgradeVariantsCount: nil, background: nil)
            func sent(_ upgrade: Int64?, prepaid: Bool, sender: EnginePeer.Id?, channel: EnginePeer.Id?, separate: Bool = false, auction: Bool = false) -> TelegramMediaActionType {
                .starGift(gift: .generic(plain), convertStars: 50, text: nil, entities: nil, nameHidden: false, savedToProfile: false, converted: false, upgraded: false,
                          canUpgrade: false, upgradeStars: upgrade, isRefunded: false, isPrepaidUpgrade: prepaid, upgradeMessageId: nil, peerId: channel, senderId: sender, savedId: nil,
                          prepaidUpgradeHash: nil, giftMessageId: nil, upgradeSeparate: separate, isAuctionAcquired: auction, toPeerId: nil, number: nil)
            }
            func rare(upgrade: Bool, transferred: Bool, prepaid: Bool, crafted: Bool, sender: EnginePeer.Id?) -> TelegramMediaActionType {
                .starGiftUnique(gift: .unique(unique), isUpgrade: upgrade, isTransferred: transferred, savedToProfile: false, canExportDate: nil, transferStars: nil, isRefunded: false,
                                isPrepaidUpgrade: prepaid, peerId: nil, senderId: sender, savedId: nil, resaleAmount: nil, canTransferDate: nil, canResaleDate: nil,
                                dropOriginalDetailsStars: nil, assigned: false, fromOffer: false, canCraftAt: nil, isCrafted: crafted, text: nil, entities: nil, nameHidden: false)
            }
            let price = CurrencyAmount(amount: .init(value: 1500, nanos: 0), currency: .stars)
            let cases: [(String, TelegramMediaActionType)] = [
                ("title", .titleUpdated(title: "Crew " + name)), ("photo", .photoUpdated(image: nil)), ("created", .groupCreated(title: "Crew " + name)),
                ("added", .addedMembers(peerIds: [bob.id, me.id])), ("addedself", .addedMembers(peerIds: [ada.id])), ("removed", .removedMembers(peerIds: [bob.id])), ("removedself", .removedMembers(peerIds: [ada.id])),
                ("link", .joinedByLink(inviter: bob.id)), ("request", .joinedByRequest), ("joined", .peerJoined), ("channel", .joinedChannel), ("community", .joinedViaCommunity(communityId: group.id)), ("birthday", .suggestedBirthday(.init(day: 1, month: 1, year: nil))),
                ("owner", .groupCreatorChange(.init(kind: .pending, targetPeerId: bob.id))),
                ("theme", .setChatTheme(chatTheme: .emoticon("🎄"))), ("notheme", .setChatTheme(chatTheme: .emoticon(""))), ("gifttheme", .setChatTheme(chatTheme: .gift(.unique(unique), []))),
                ("suggestphoto", .suggestedProfilePhoto(image: nil)), ("wallpaper", .setChatWallpaper(wallpaper: .color(0), forBoth: false)), ("wallpaperboth", .setChatWallpaper(wallpaper: .color(0), forBoth: true)),
                ("samewallpaper", .setSameChatWallpaper(wallpaper: .color(0))),
                ("sharing", .copyProtectionToggle(previousValue: false, newValue: true)), ("sharing2", .copyProtectionToggle(previousValue: true, newValue: false)),
                ("ask", .copyProtectionRequest(hasExpired: false, previousValue: false, newValue: true)), ("expired", .copyProtectionRequest(hasExpired: true, previousValue: false, newValue: true)),
                ("offer", .starGiftPurchaseOffer(gift: .unique(unique), amount: price, expireDate: 1, isAccepted: false, isDeclined: false)),
                ("rejected", .starGiftPurchaseOfferDeclined(gift: .unique(unique), amount: price, hasExpired: false)), ("offerexpired", .starGiftPurchaseOfferDeclined(gift: .unique(unique), amount: price, hasExpired: true)),
                ("gift", sent(nil, prepaid: false, sender: nil, channel: nil)), ("giftupgrade", sent(25, prepaid: true, sender: nil, channel: nil)), ("giftboth", sent(25, prepaid: false, sender: nil, channel: nil)),
                ("giftchannel", sent(nil, prepaid: false, sender: bob.id, channel: group.id)), ("giftauthor", sent(nil, prepaid: false, sender: ada.id, channel: group.id)), ("giftauction", sent(nil, prepaid: false, sender: nil, channel: nil, auction: true)),
                ("crafted", rare(upgrade: false, transferred: false, prepaid: false, crafted: true, sender: nil)), ("transferred", rare(upgrade: false, transferred: true, prepaid: false, crafted: false, sender: nil)),
                ("upgraded", rare(upgrade: true, transferred: false, prepaid: false, crafted: false, sender: nil)), ("upgradedsent", rare(upgrade: true, transferred: false, prepaid: false, crafted: false, sender: bob.id)), ("upgradedprepaid", rare(upgrade: true, transferred: false, prepaid: true, crafted: false, sender: nil)),
                ("results", .giveawayResults(winners: 3, unclaimed: 0, stars: false)), ("results2", .giveawayResults(winners: 3, unclaimed: 2, stars: true)), ("results3", .giveawayResults(winners: 0, unclaimed: 2, stars: false)),
                ("postsuccess", .suggestedPostSuccess(amount: price)),
            ]
            for (label, action) in cases {
                for (side, author) in [("other", ada), ("me", me)] {
                    for (place, chat) in [("group", group as EngineRawPeer), ("person", ada)] {
                        let message = MessageTextTestFixtures.message(peerId: chat.id, flags: side == "me" ? [] : [.Incoming], author: author, media: [TelegramMediaAction(action: action)], peers: peers)
                        for (reader, text) in [("list", chatListPreviewText(accountPeerId: me.id, for: message).text), ("reply", chatListPreviewText(accountPeerId: me.id, for: message, isReplied: true).text),
                                               ("note", chatListPreviewText(accountPeerId: me.id, for: message, notifications: true).text), ("raw", serviceMessageText(message, accountPeerId: me.id).0)] {
                            print("LINE \(n) \(label) \(side) \(place) \(reader) = \(text.replacingOccurrences(of: "\n", with: "⏎"))")
                        }
                        if n == 0, side == "other", place == "group" { print("TIME \(label) line: 200 lines \(best { _ = chatListPreviewText(accountPeerId: me.id, for: message) }) us | document alone 0 us") }
                    }
                }
            }
        }
    }
}
