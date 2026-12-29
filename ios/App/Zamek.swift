import ActivityKit
import Foundation

/// Živá aktivita na zamknuté obrazovce: odpočet a průběh letu běží samy, bez internetu.
@MainActor
enum Zamek {
    static let predem: TimeInterval = 3 * 3600

    static func obsah(_ l: Let, ted: Date) -> ActivityContent<LetAttributes.ContentState> {
        let leti = ted >= l.odlet
        let s = LetAttributes.ContentState(odlet: l.odlet, prilet: l.prilet, odletText: l.depT, priletText: l.arrT, gate: l.gate, terminal: l.terminal, gateKam: l.gateKam, zpozdeni: l.zpozdeni, veVzduchu: leti)
        // Zastarání obsahu použijeme jako přepnutí: před odletem na let, za letu na přistání.
        return ActivityContent(state: s, staleDate: leti ? l.prilet : l.odlet)
    }

    static func srovnej(_ lety: [Let], ted: Date = Date()) async {
        let bezici = Activity<LetAttributes>.activities
        let cil = Volby.zamek ? lety.filter { !$0.zruseno && $0.prilet > ted && $0.odlet < ted.addingTimeInterval(7 * 86400) }.min { $0.dep < $1.dep } : nil
        for a in bezici where a.attributes.id != cil?.id { await a.end(nil, dismissalPolicy: .immediate) }
        guard let l = cil, ActivityAuthorizationInfo().areActivitiesEnabled else { return }

        let novy = obsah(l, ted: ted)
        if let a = bezici.first(where: { $0.attributes.id == l.id }) {
            if a.activityState == .active || a.activityState == .stale {
                if a.content.state != novy.state { await a.update(novy) }
                return
            }
            if a.content.state == novy.state, ted < l.odlet.addingTimeInterval(-predem) { return }
            await a.end(nil, dismissalPolicy: .immediate)
        }
        let at = LetAttributes(id: l.id, cislo: l.cislo, spol: l.spol, od: l.od, odMesto: l.odMesto, kam: l.kam, kamMesto: l.kamMesto)
        let start = l.odlet.addingTimeInterval(-predem)
        do {
            if ted >= start {
                _ = try Activity.request(attributes: at, content: novy, pushType: nil)
            } else if #available(iOS 26.0, *) {
                let v = AlertConfiguration(title: "Let \(l.cislo)", body: "Odlet v \(l.depT), odpočet je na zamknuté obrazovce.", sound: .default)
                _ = try Activity.request(attributes: at, content: novy, pushType: nil, style: .standard, alertConfiguration: v, start: start)
            }
        } catch { print("Živá aktivita:", error.localizedDescription) }
    }
}
