import ActivityKit
import Foundation

/// Údaje pro zamknutou obrazovku. Neměnná část je let, měnit se může čas, gate a zpoždění.
struct LetAttributes: ActivityAttributes {
    struct ContentState: Codable, Hashable {
        var odlet: Date
        var prilet: Date
        var odletText: String
        var priletText: String
        var gate: String
        var terminal: String
        var gateKam: String
        var zpozdeni: Int
        var veVzduchu: Bool
    }
    var id: String
    var cislo: String
    var spol: String
    var od: String
    var odMesto: String
    var kam: String
    var kamMesto: String
}
