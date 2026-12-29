import Foundation
import UserNotifications

/// Místní upozornění. Plánují se předem v telefonu, takže přijdou i bez internetu.
enum Upozorneni {
    struct Zprava: Equatable { var klic: String; var kdy: Date; var nadpis: String; var text: String }

    static func zpravy(_ l: Let) -> [Zprava] {
        guard !l.zruseno else { return [] }
        let odkud = [l.terminal.isEmpty ? nil : "terminál \(l.terminal)", l.gate.isEmpty ? nil : "gate \(l.gate)"].compactMap { $0 }.joined(separator: ", ")
        let misto = odkud.isEmpty ? "" : " Odlet: \(odkud)."
        let vyraz = l.vyraz.map { Date(timeIntervalSince1970: $0 / 1000) }
        return [
            Zprava(klic: "den", kdy: l.odlet.addingTimeInterval(-24 * 3600), nadpis: "Zítra letíš: \(l.trasa)", text: "\(l.cislo), odlet v \(l.depT). Otevři aplikaci a ověř gate a čas."),
            Zprava(klic: "vyraz", kdy: vyraz ?? l.odlet.addingTimeInterval(-3 * 3600), nadpis: vyraz == nil ? "Odlet za 3 hodiny" : "Čas vyrazit na letiště\(l.prijezd.map { ", buď tam v \($0)" } ?? "")", text: "\(l.cislo), \(l.trasa), odlet v \(l.depT).\(misto)"),
            Zprava(klic: "nastup", kdy: l.odlet.addingTimeInterval(-45 * 60), nadpis: l.gate.isEmpty ? "Odlet za 45 minut" : "Odlet za 45 minut, gate \(l.gate)", text: "\(l.cislo), \(l.trasa). Čas odletu \(l.depT) zkontroluj na tabuli."),
            Zprava(klic: "pristani", kdy: l.prilet.addingTimeInterval(-40 * 60), nadpis: "Přílet za 40 minut", text: "\(l.kamMesto), místní čas příletu \(l.arrT).\(l.gateKam.isEmpty ? "" : " Gate \(l.gateKam).")"),
        ]
    }

    static func naplanuj(_ lety: [Let], ted: Date = Date()) {
        let c = UNUserNotificationCenter.current()
        guard Volby.upozorneni else { c.removeAllPendingNotificationRequests(); return }
        let vse = lety.flatMap { l in zpravy(l).filter { $0.kdy > ted.addingTimeInterval(5) }.map { (l.id, $0) } }
        guard !vse.isEmpty else { c.removeAllPendingNotificationRequests(); return }
        c.requestAuthorization(options: [.alert, .sound]) { povoleno, _ in
            c.removeAllPendingNotificationRequests()
            guard povoleno else { return }
            for (id, z) in vse.prefix(60) {
                let o = UNMutableNotificationContent()
                o.title = z.nadpis; o.body = z.text; o.sound = .default; o.threadIdentifier = id
                let k = UNTimeIntervalNotificationTrigger(timeInterval: max(1, z.kdy.timeIntervalSinceNow), repeats: false)
                c.add(UNNotificationRequest(identifier: "\(id)|\(z.klic)", content: o, trigger: k), withCompletionHandler: nil)
            }
        }
    }
}
