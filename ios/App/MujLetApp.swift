import SwiftUI

@main
struct MujLetApp: App {
    @State private var nastaveni = false
    @Environment(\.scenePhase) private var faze

    var body: some Scene {
        WindowGroup {
            Okno { nastaveni = true }
                .ignoresSafeArea()
                .background(Color("Pozadi").ignoresSafeArea())
                .statusBarHidden(false)
                .preferredColorScheme(.dark)
                .sheet(isPresented: $nastaveni) { Nastaveni() }
                .onChange(of: faze, initial: true) { _, f in
                    guard f == .active else { return }
                    Task { await Zamek.srovnej(Volby.lety) }
                    Task.detached(priority: .utility) { await Mraky.obnov() }
                }
        }
    }
}

struct Nastaveni: View {
    @Environment(\.dismiss) private var zavri
    @State private var upozorneni = Volby.upozorneni
    @State private var zamek = Volby.zamek
    @State private var klic = Klicenka.klic

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    Toggle("Upozornění na let", isOn: $upozorneni)
                    Toggle("Odpočet na zamknuté obrazovce", isOn: $zamek)
                } footer: {
                    Text("Upozornění přijde den předem, když máš vyrazit na letiště, 45 minut před odletem a 40 minut před příletem. Odpočet se objeví 3 hodiny před odletem. Na iOS 17 a 18 je potřeba aplikaci v té době otevřít.")
                }
                Section {
                    SecureField("Klíč k Claude API", text: $klic).textInputAutocapitalization(.never).autocorrectionDisabled()
                } header: { Text("Ověřování přes Claude") } footer: {
                    Text("Nepovinné. S vlastním klíčem z platform.claude.com aplikace ověří čas, gate a teplotu a najde průvodce letištěm. Dotazy se platí podle ceníku API, předplatné Claude se na ně nevztahuje. Klíč zůstává v klíčence telefonu.")
                }
            }
            .navigationTitle("Nastavení")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar { ToolbarItem(placement: .confirmationAction) { Button("Hotovo") { zavri() } } }
        }
        .onDisappear {
            Volby.upozorneni = upozorneni; Volby.zamek = zamek; Klicenka.klic = klic
            Upozorneni.naplanuj(Volby.lety)
            Task { await Zamek.srovnej(Volby.lety) }
        }
    }
}
