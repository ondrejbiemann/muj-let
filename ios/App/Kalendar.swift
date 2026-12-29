import EventKit
import Foundation

/// Lety z kalendáře iPhonu. Čte se jen na klepnutí a události neopustí telefon.
enum Kalendar {
    static func udalosti(od: Double, do kon: Double) async throws -> String {
        let s = EKEventStore()
        guard (try? await s.requestFullAccessToEvents()) == true else { return "zakaz" }
        let p = s.predicateForEvents(withStart: Date(timeIntervalSince1970: od / 1000), end: Date(timeIntervalSince1970: kon / 1000), calendars: nil)
        let u: [[String: Any]] = s.events(matching: p).prefix(1500).map { e in
            ["nazev": e.title ?? "", "misto": e.location ?? "", "popis": String((e.notes ?? "").prefix(4000)), "od": e.startDate.timeIntervalSince1970 * 1000, "do": e.endDate.timeIntervalSince1970 * 1000]
        }
        return String(data: try JSONSerialization.data(withJSONObject: u), encoding: .utf8) ?? "[]"
    }
}
