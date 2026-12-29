import ActivityKit
import SwiftUI
import WidgetKit

@main
struct Zivot: WidgetBundle {
    var body: some Widget { LetNaZamku() }
}

private let akcent = Color(red: 1, green: 194 / 255, blue: 125 / 255)
private let tma = Color(red: 15 / 255, green: 26 / 255, blue: 56 / 255)

/// Co se právě děje. Přepnutí obstará zastarání obsahu, i když aplikace neběží.
private struct Stav {
    let nadpis: String, cil: Date?, od: Date
    init(_ s: LetAttributes.ContentState, _ stary: Bool, _ kam: String) {
        if s.veVzduchu && stary { nadpis = "Podle času přistáno"; cil = nil; od = s.odlet } else if s.veVzduchu || stary { nadpis = "Do cíle zbývá"; cil = s.prilet; od = s.odlet } else { nadpis = "Odlet za"; cil = s.odlet; od = s.odlet.addingTimeInterval(-3 * 3600) }
    }
}

private struct Odpocet: View {
    let cil: Date
    var body: some View { Text(timerInterval: min(Date(), cil)...cil, countsDown: true).monospacedDigit() }
}

private struct Karta: View {
    let a: LetAttributes, s: LetAttributes.ContentState, stary: Bool
    var body: some View {
        let t = Stav(s, stary, a.kamMesto)
        VStack(alignment: .leading, spacing: 10) {
            HStack {
                Text(a.cislo).fontWeight(.semibold)
                Text(a.spol).foregroundStyle(.white.opacity(0.75)).lineLimit(1)
                Spacer()
                Text(vpravo(t)).fontWeight(.medium).foregroundStyle(akcent).lineLimit(1)
            }.font(.subheadline)
            HStack(alignment: .lastTextBaseline) {
                VStack(alignment: .leading, spacing: 0) {
                    Text(t.nadpis).font(.subheadline).foregroundStyle(.white.opacity(0.75))
                    if let c = t.cil { Odpocet(cil: c).font(.system(size: 38, weight: .semibold, design: .rounded)) } else { Text(a.kamMesto).font(.system(size: 32, weight: .semibold, design: .rounded)) }
                }
                Spacer(minLength: 8)
                Image(systemName: s.veVzduchu || stary ? "airplane" : "airplane.departure").font(.title2).foregroundStyle(akcent).accessibilityHidden(true)
            }
            if let c = t.cil { ProgressView(timerInterval: t.od...c, countsDown: false, label: { EmptyView() }, currentValueLabel: { EmptyView() }).tint(akcent) } else { ProgressView(value: 1).tint(akcent) }
            HStack {
                Text("\(a.od) \(s.odletText)")
                Spacer()
                Text("\(a.kam) \(s.priletText)")
            }.font(.subheadline.weight(.medium)).monospacedDigit()
        }
        .foregroundStyle(.white)
        .padding(16)
    }
    private func vpravo(_ t: Stav) -> String {
        if !(s.veVzduchu || stary) { if !s.gate.isEmpty { return "Gate \(s.gate)" } } else if !s.gateKam.isEmpty { return "Gate \(s.gateKam)" }
        return s.zpozdeni >= 5 ? "Zpoždění \(s.zpozdeni) min" : ""
    }
}

struct LetNaZamku: Widget {
    var body: some WidgetConfiguration {
        ActivityConfiguration(for: LetAttributes.self) { k in
            Karta(a: k.attributes, s: k.state, stary: k.isStale)
                .activityBackgroundTint(tma)
                .activitySystemActionForegroundColor(.white)
        } dynamicIsland: { k in
            let t = Stav(k.state, k.isStale, k.attributes.kamMesto)
            return DynamicIsland {
                DynamicIslandExpandedRegion(.leading) { VStack(alignment: .leading) { Text(k.attributes.od).font(.title3.weight(.semibold)); Text(k.state.odletText).font(.caption) }.padding(.leading, 4) }
                DynamicIslandExpandedRegion(.trailing) { VStack(alignment: .trailing) { Text(k.attributes.kam).font(.title3.weight(.semibold)); Text(k.state.priletText).font(.caption) }.padding(.trailing, 4) }
                DynamicIslandExpandedRegion(.center) { VStack { Text(t.nadpis).font(.caption).foregroundStyle(.secondary); if let c = t.cil { Odpocet(cil: c).font(.title2.weight(.semibold)).multilineTextAlignment(.center) } } }
                DynamicIslandExpandedRegion(.bottom) { if let c = t.cil { ProgressView(timerInterval: t.od...c, countsDown: false, label: { EmptyView() }, currentValueLabel: { EmptyView() }).tint(akcent).padding(.horizontal, 4) } }
            } compactLeading: { Image(systemName: "airplane").foregroundStyle(akcent)
            } compactTrailing: { if let c = t.cil { Odpocet(cil: c).frame(maxWidth: 60).foregroundStyle(akcent) } else { Text(k.attributes.kam) }
            } minimal: { Image(systemName: "airplane").foregroundStyle(akcent) }
        }
    }
}
