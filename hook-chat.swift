import InputDataUI
import LoomApp
import PlatformServices

public func showSampleQuestions(for window: PlatformWindow) {
    let name = "**[a](b)**"
    let texts = [webAppAlertInformation("location", name),
                 webAppAlertInformation("download", name, "a**b.pdf", " (2 MB)"),
                 webAppAlertInformation("contactUnblock", name)]
    func ask(_ index: Int) { if index < texts.count { LoomAppUI.ask(plain: texts[index], for: window) { _ in ask(index + 1) } } }
    ask(0)
}
