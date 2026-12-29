import Foundation
import WebKit

/// Podává webové části soubory z telefonu pod adresou mujlet://app/. Nic se nestahuje.
final class Soubory: NSObject, WKURLSchemeHandler {
    private let web = Bundle.main.bundleURL.appendingPathComponent("web", isDirectory: true)

    static func typ(_ jmeno: String, _ d: Data) -> String {
        switch (jmeno as NSString).pathExtension.lowercased() {
        case "html": return "text/html; charset=utf-8"
        case "js": return "text/javascript; charset=utf-8"
        case "json": return "application/json; charset=utf-8"
        case "webp": return d.first == 0xFF ? "image/jpeg" : d.first == 0x89 ? "image/png" : "image/webp"
        default: return "application/octet-stream"
        }
    }

    static func cesta(_ u: URL) -> String? {
        let p = u.path.split(separator: "/").map(String.init)
        return p.contains("..") ? nil : p.isEmpty ? "index.html" : p.joined(separator: "/")
    }

    func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
        guard let u = task.request.url, let c = Self.cesta(u) else { task.didFailWithError(URLError(.badURL)); return }
        let d = (try? Data(contentsOf: Mraky.slozka.appendingPathComponent(c))) ?? (try? Data(contentsOf: web.appendingPathComponent(c), options: .mappedIfSafe))
        guard let d, let o = HTTPURLResponse(url: u, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: ["Content-Type": Self.typ(c, d), "Content-Length": String(d.count), "Cache-Control": "no-cache"]) else {
            task.didFailWithError(URLError(.fileDoesNotExist)); return
        }
        task.didReceive(o); task.didReceive(d); task.didFinish()
    }

    func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {}
}
