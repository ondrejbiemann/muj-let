import Foundation

/// Dotazy na internet: skutečná poloha letadla a hledání přes Claude s vlastním klíčem uživatele.
enum Sit {
    enum Chyba: Error { case odpoved(Int), prazdna }

    static func json(_ r: URLRequest) async throws -> [String: Any] {
        let (d, o) = try await URLSession.shared.data(for: r)
        let kod = (o as? HTTPURLResponse)?.statusCode ?? 0
        guard kod == 200 else { throw Chyba.odpoved(kod) }
        guard let j = try JSONSerialization.jsonObject(with: d) as? [String: Any] else { throw Chyba.prazdna }
        return j
    }

    /// adsb.lol, licence ODbL. Vrací JSON {lat, lon, kmh, m, zem} nebo {}.
    static func poloha(_ znak: String) async throws -> String {
        let z = znak.uppercased().filter { $0.isASCII && ($0.isLetter || $0.isNumber) }
        guard !z.isEmpty, let u = URL(string: "https://api.adsb.lol/v2/callsign/\(z)") else { return "{}" }
        let j = try await json(URLRequest(url: u, timeoutInterval: 15))
        return vyberPolohu(j)
    }

    static func vyberPolohu(_ j: [String: Any]) -> String {
        guard let ac = j["ac"] as? [[String: Any]], let a = ac.first(where: { $0["lat"] is NSNumber && $0["lon"] is NSNumber }) else { return "{}" }
        let cislo = { (k: String) -> Double in (a[k] as? NSNumber)?.doubleValue ?? 0 }
        let zem = (a["alt_baro"] as? String) == "ground"
        let o: [String: Any] = ["lat": cislo("lat"), "lon": cislo("lon"), "kmh": cislo("gs") * 1.852, "m": cislo("alt_baro") * 0.3048, "zem": zem]
        return (try? JSONSerialization.data(withJSONObject: o)).flatMap { String(data: $0, encoding: .utf8) } ?? "{}"
    }

    static func claude(_ text: String, klic: String) async throws -> String {
        var zpravy: [[String: Any]] = [["role": "user", "content": text]]
        for _ in 0..<4 {
            var r = URLRequest(url: URL(string: "https://api.anthropic.com/v1/messages")!, timeoutInterval: 180)
            r.httpMethod = "POST"
            r.setValue(klic, forHTTPHeaderField: "x-api-key")
            r.setValue("2023-06-01", forHTTPHeaderField: "anthropic-version")
            r.setValue("application/json", forHTTPHeaderField: "content-type")
            r.httpBody = try JSONSerialization.data(withJSONObject: ["model": "claude-haiku-5-5", "max_tokens": 4000, "messages": zpravy, "tools": [["type": "web_search_20250305", "name": "web_search", "max_uses": 5]]] as [String: Any])
            let j = try await json(r)
            guard let obsah = j["content"] as? [[String: Any]] else { throw Chyba.prazdna }
            if (j["stop_reason"] as? String) == "pause_turn" { zpravy.append(["role": "assistant", "content": obsah]); continue }
            // Odpověď je až za posledním hledáním, úvodní věty před ním by JSON rozbily.
            let od = obsah.lastIndex { ($0["type"] as? String) == "web_search_tool_result" }.map { $0 + 1 } ?? 0
            return obsah[od...].compactMap { ($0["type"] as? String) == "text" ? $0["text"] as? String : nil }.joined()
        }
        throw Chyba.prazdna
    }
}
