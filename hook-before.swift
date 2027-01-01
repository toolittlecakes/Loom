import InputDataUI
import LoomApp
import PlatformServices

public func showSampleQuestions(for window: PlatformWindow) {
    let name = "**[a](b)**"
    let texts = [webAppAlertInformation { L.webApp.locationPermissionText($0.insert(name), $0.insert(name)) },
                 webAppAlertInformation { L.webapp.documentDownloadInfo($0.insert(name), "**" + $0.insert("a**b.pdf") + "**" + $0.insert(" (2 MB)")) },
                 webAppAlertInformation { L.conversation.shareBotContactConfirmationUnblock($0.insert(name)) }]
    func ask(_ index: Int) { if index < texts.count { LoomAppUI.ask(plain: texts[index], for: window) { _ in ask(index + 1) } } }
    ask(0)
}
