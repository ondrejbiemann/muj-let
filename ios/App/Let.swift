import Foundation

/// Uložený let tak, jak ho posílá webová část (most/telefon.js).
struct Let: Codable, Equatable {
    var id: String
    var cislo: String
    var spol: String
    var od: String
    var odMesto: String
    var kam: String
    var kamMesto: String
    var dep: Double
    var arr: Double
    var depT: String
    var arrT: String
    var gate: String
    var terminal: String
    var gateKam: String
    var zpozdeni: Int
    var zruseno: Bool
    var aktivni: Bool
    /// Kdy vyrazit na letiště (ms) a kdy tam být, podle průvodce ve webové části.
    var vyraz: Double?
    var prijezd: String?

    var odlet: Date { Date(timeIntervalSince1970: dep / 1000) }
    var prilet: Date { Date(timeIntervalSince1970: arr / 1000) }
    var trasa: String { "\(odMesto) – \(kamMesto)" }

    static func nacti(_ json: String) -> [Let] {
        (try? JSONDecoder().decode([Let].self, from: Data(json.utf8))) ?? []
    }
}

enum Volby {
    static var upozorneni: Bool {
        get { UserDefaults.standard.object(forKey: "upozorneni") as? Bool ?? true }
        set { UserDefaults.standard.set(newValue, forKey: "upozorneni") }
    }
    static var zamek: Bool {
        get { UserDefaults.standard.object(forKey: "zamek") as? Bool ?? true }
        set { UserDefaults.standard.set(newValue, forKey: "zamek") }
    }
    /// Poslední seznam letů, aby šla upozornění přeplánovat i po změně nastavení.
    static var lety: [Let] {
        get { Let.nacti(UserDefaults.standard.string(forKey: "lety") ?? "[]") }
        set { UserDefaults.standard.set((try? JSONEncoder().encode(newValue)).flatMap { String(data: $0, encoding: .utf8) }, forKey: "lety") }
    }
}
