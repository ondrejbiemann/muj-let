import Foundation
import Security

/// Klíč k API je jen v klíčence telefonu, nikam jinam se neukládá.
enum Klicenka {
    private static let zaklad: [String: Any] = [kSecClass as String: kSecClassGenericPassword, kSecAttrService as String: "cz.mujlet.klic"]

    static var klic: String {
        get {
            var q = zaklad; q[kSecReturnData as String] = true; q[kSecMatchLimit as String] = kSecMatchLimitOne
            var v: CFTypeRef?
            guard SecItemCopyMatching(q as CFDictionary, &v) == errSecSuccess, let d = v as? Data else { return "" }
            return String(data: d, encoding: .utf8) ?? ""
        }
        set {
            SecItemDelete(zaklad as CFDictionary)
            let t = newValue.trimmingCharacters(in: .whitespacesAndNewlines)
            guard !t.isEmpty else { return }
            var q = zaklad; q[kSecValueData as String] = Data(t.utf8); q[kSecAttrAccessible as String] = kSecAttrAccessibleWhenUnlockedThisDeviceOnly
            SecItemAdd(q as CFDictionary, nil)
        }
    }
}
