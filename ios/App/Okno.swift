import SwiftUI
import UIKit
import WebKit

/// Webová část aplikace a most do telefonu.
struct Okno: UIViewRepresentable {
    let nastaveni: () -> Void

    func makeCoordinator() -> Most { Most(nastaveni) }

    func makeUIView(context: Context) -> WKWebView {
        let k = WKWebViewConfiguration()
        k.setURLSchemeHandler(Soubory(), forURLScheme: "mujlet")
        k.allowsInlineMediaPlayback = true
        for n in ["lety", "nastaveni", "odkaz"] { k.userContentController.add(context.coordinator, name: n) }
        k.userContentController.addScriptMessageHandler(context.coordinator.dotazy, contentWorld: .page, name: "dotaz")
        if let u = Bundle.main.url(forResource: "telefon", withExtension: "js"), let s = try? String(contentsOf: u, encoding: .utf8) {
            k.userContentController.addUserScript(WKUserScript(source: s, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        }
        let w = WKWebView(frame: .zero, configuration: k)
        w.isOpaque = false
        w.backgroundColor = UIColor(red: 15 / 255, green: 26 / 255, blue: 56 / 255, alpha: 1)
        w.scrollView.contentInsetAdjustmentBehavior = .never
        w.scrollView.isScrollEnabled = false
        w.navigationDelegate = context.coordinator
        w.isInspectable = true
        w.load(URLRequest(url: URL(string: "mujlet://app/index.html")!))
        return w
    }

    func updateUIView(_ w: WKWebView, context: Context) {}
}

final class Most: NSObject, WKScriptMessageHandler, WKNavigationDelegate {
    private let nastaveni: () -> Void
    let dotazy = Dotazy()
    init(_ n: @escaping () -> Void) { nastaveni = n }

    func userContentController(_ c: WKUserContentController, didReceive m: WKScriptMessage) {
        let text = m.body as? String ?? ""
        switch m.name {
        case "lety":
            let l = Let.nacti(text)
            Volby.lety = l
            Upozorneni.naplanuj(l)
            Task { @MainActor in await Zamek.srovnej(l) }
        case "nastaveni": nastaveni()
        case "odkaz": if let u = URL(string: text), u.scheme == "https" || u.scheme == "http" { UIApplication.shared.open(u) }
        default: break
        }
    }

    /// Systém občas web na pozadí ukončí. Po návratu ho načteme znovu, let je uložený.
    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { webView.reload() }
}

/// Dotazy, na které web čeká: má uživatel klíč, kde je letadlo, zeptej se Claude.
final class Dotazy: NSObject, WKScriptMessageHandlerWithReply {
    func userContentController(_ c: WKUserContentController, didReceive m: WKScriptMessage) async -> (Any?, String?) {
        await Self.odpovez(m.body as? String ?? "")
    }

    static func odpovez(_ zprava: String) async -> (Any?, String?) {
        let j = (try? JSONSerialization.jsonObject(with: Data(zprava.utf8)) as? [String: Any]) ?? [:]
        do {
            switch j["akce"] as? String ?? "" {
            case "maklic": return (Klicenka.klic.isEmpty ? "ne" : "ano", nil)
            case "kalendar": return (try await Kalendar.udalosti(od: j["od"] as? Double ?? 0, do: j["do"] as? Double ?? 0), nil)
            case "poloha": return (try await Sit.poloha(j["znak"] as? String ?? ""), nil)
            case "claude":
                let k = Klicenka.klic
                return k.isEmpty ? (nil, "neni") : (try await Sit.claude(j["text"] as? String ?? "", klic: k), nil)
            default: return (nil, "neznamy dotaz")
            }
        } catch Sit.Chyba.odpoved(let kod) { return (nil, "odpoved \(kod)")
        } catch { return (nil, error.localizedDescription) }
    }
}
