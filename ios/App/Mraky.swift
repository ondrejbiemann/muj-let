import CoreGraphics
import Foundation
import ImageIO

/// Aktuální družicové mraky a srážky. Stáhnou se, když je připojení, a zůstanou v telefonu.
enum Mraky {
    static let slozka = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appendingPathComponent("obnova", isDirectory: true)
    static let zdroj = "https://github.com/adejong5/cloudy-marble/releases/download/latest/"

    static func obnov() async {
        let znacka = slozka.appendingPathComponent("oblacnost.json")
        if let d = (try? FileManager.default.attributesOfItem(atPath: znacka.path))?[.modificationDate] as? Date, Date().timeIntervalSince(d) < 3 * 3600 { return }
        do {
            async let a = stahni("8192x4096-clouds.jpg"), b = stahni("4096x2048-rain-alpha.png"), c = stahni("layers.json")
            let (mraky, dest, popis) = try await (a, b, c)
            guard let j = try JSONSerialization.jsonObject(with: popis) as? [String: Any], let vrstvy = j["layers"] as? [[String: Any]],
                  let v = vrstvy.first(where: { $0["id"] as? String == "clouds" }), let cas = v["time"] as? String else { return }
            try FileManager.default.createDirectory(at: slozka, withIntermediateDirectories: true)
            try autoreleasepool {
                let evropa = CGRect(x: 154.0 / 360, y: 23.0 / 180, width: 72.0 / 360, height: 43.0 / 180), cely = CGRect(x: 0, y: 0, width: 1, height: 1)
                guard let m = obraz(mraky), let r = obraz(dest) else { return }
                try uloz(m, cely, 4096, 2048, jako: "oblacnost-svet.webp", typ: "public.jpeg", alfa: false)
                try uloz(m, evropa, 1638, 978, jako: "oblacnost.webp", typ: "public.jpeg", alfa: false)
                try uloz(r, cely, 2048, 1024, jako: "dest-svet.webp", typ: "public.png", alfa: true)
                try uloz(r, evropa, 819, 489, jako: "dest.webp", typ: "public.png", alfa: true)
                let o: [String: Any] = ["cas": cas, "zdroj": v["source"] as? String ?? "", "projekt": "https://github.com/adejong5/cloudy-marble"]
                try JSONSerialization.data(withJSONObject: o).write(to: znacka, options: .atomic)
            }
        } catch { print("Mraky:", error.localizedDescription) }
    }

    private static func stahni(_ s: String) async throws -> Data {
        let (d, o) = try await URLSession.shared.data(from: URL(string: zdroj + s)!)
        guard (o as? HTTPURLResponse)?.statusCode == 200 else { throw URLError(.badServerResponse) }
        return d
    }

    private static func obraz(_ d: Data) -> CGImage? {
        CGImageSourceCreateWithData(d as CFData, nil).flatMap { CGImageSourceCreateImageAtIndex($0, 0, nil) }
    }

    /// Výřez (v podílech obrázku) převede na šedý obrázek. U srážek nese množství průhlednost.
    private static func uloz(_ i: CGImage, _ vyrez: CGRect, _ w: Int, _ h: Int, jako jmeno: String, typ: String, alfa: Bool) throws {
        let W = CGFloat(i.width), H = CGFloat(i.height), cil = CGRect(x: 0, y: 0, width: w, height: h)
        guard let c = i.cropping(to: CGRect(x: vyrez.minX * W, y: vyrez.minY * H, width: vyrez.width * W, height: vyrez.height * H)),
              let s = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue) else { throw CocoaError(.fileWriteUnknown) }
        s.interpolationQuality = .high
        if alfa {
            guard let b = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { throw CocoaError(.fileWriteUnknown) }
            b.interpolationQuality = .high; b.draw(c, in: cil); b.setBlendMode(.sourceIn); b.setFillColor(red: 1, green: 1, blue: 1, alpha: 1); b.fill(cil)
            s.setFillColor(gray: 0, alpha: 1); s.fill(cil)
            if let bile = b.makeImage() { s.draw(bile, in: cil) }
        } else { s.draw(c, in: cil) }
        let kam = slozka.appendingPathComponent(jmeno), docasny = slozka.appendingPathComponent(jmeno + ".nove")
        guard let o = s.makeImage(), let z = CGImageDestinationCreateWithURL(docasny as CFURL, typ as CFString, 1, nil) else { throw CocoaError(.fileWriteUnknown) }
        CGImageDestinationAddImage(z, o, [kCGImageDestinationLossyCompressionQuality as String: 0.8] as CFDictionary)
        guard CGImageDestinationFinalize(z) else { throw CocoaError(.fileWriteUnknown) }
        try? FileManager.default.removeItem(at: kam)
        try FileManager.default.moveItem(at: docasny, to: kam)
    }
}
