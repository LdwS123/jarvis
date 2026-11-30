// Steve.app : le tableau de bord dans sa propre fenêtre, comme une vraie app du Mac (Dock, ⌘Tab, Spotlight).
// Fabriquée par outils/construire_steve.sh. Elle ne parle qu'à Steve, sur ce Mac (http://127.0.0.1:<port>/) :
// le tableau et les Réglages s'ouvrent dedans, tout autre lien part dans ton navigateur. Pas de micro ni de caméra
// ici (Steve a son propre micro). Si Steve ne tourne pas encore, elle l'attend, et lance Jervis.app une fois si
// aucun Jervis ne tourne.
import AppKit
import WebKit

let infos = Bundle.main.infoDictionary ?? [:]
let prenom = infos["CFBundleName"] as? String ?? "Steve"
let port = Int(infos["JervisPort"] as? String ?? "") ?? 8765
let dossier = infos["JervisDossier"] as? String ?? (NSHomeDirectory() + "/Jervis")
let accueil = URL(string: "http://127.0.0.1:\(port)/")!
let pagesDedans: Set<String> = ["/", "/reglages"]
let fond = NSColor(red: 0.016, green: 0.055, blue: 0.11, alpha: 1)

let attente = """
<!doctype html><meta charset="utf-8"><style>
html,body{margin:0;height:100%;background:#040e1c;color:#cfe8f5;font:15px -apple-system,system-ui,sans-serif}
body{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px}
.r{width:64px;height:64px;border-radius:50%;border:2px solid #5ec8f0;border-top-color:transparent;
animation:t 1.1s linear infinite}@keyframes t{to{transform:rotate(1turn)}}small{opacity:.6}
</style><div class="r"></div><div>\(prenom) démarre…</div><small>__DETAIL__</small>
"""

final class Delegue: NSObject, NSApplicationDelegate, NSWindowDelegate, WKNavigationDelegate, WKUIDelegate {
    var fenetre: NSWindow!
    var vue: WKWebView!
    var essais = 0
    var lanceEssaye = false
    var enAttente = false

    func applicationDidFinishLaunching(_ notification: Notification) {
        construireMenus()
        let reglage = WKWebViewConfiguration()
        reglage.websiteDataStore = .default()  // ce que la page retient (onglet, brouillon) survit d'une fois à l'autre
        vue = WKWebView(frame: .zero, configuration: reglage)
        vue.navigationDelegate = self
        vue.uiDelegate = self
        vue.allowsMagnification = true
        vue.underPageBackgroundColor = fond
        fenetre = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 1180, height: 820),
                           styleMask: [.titled, .closable, .miniaturizable, .resizable],
                           backing: .buffered, defer: false)
        fenetre.title = prenom
        fenetre.titlebarAppearsTransparent = true
        fenetre.appearance = NSAppearance(named: .darkAqua)
        fenetre.backgroundColor = fond
        fenetre.minSize = NSSize(width: 420, height: 560)
        fenetre.isReleasedWhenClosed = false
        fenetre.contentView = vue
        fenetre.delegate = self
        fenetre.center()
        fenetre.setFrameAutosaveName("Steve")  // taille et place retenues
        fenetre.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps: true)
        sonder()
    }

    // La fenêtre fermée, l'app reste dans le Dock ; un clic dessus la rouvre.
    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { false }

    func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows: Bool) -> Bool {
        montrer()
        return true
    }

    @objc func montrer() {
        fenetre.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps: true)
    }

    // Steve répond-il ? Une simple question HEAD : n'importe quelle réponse HTTP veut dire qu'il est là.
    func sonder() {
        var requete = URLRequest(url: accueil, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 2)
        requete.httpMethod = "HEAD"
        URLSession.shared.dataTask(with: requete) { _, reponse, _ in
            DispatchQueue.main.async {
                if reponse is HTTPURLResponse {
                    self.enAttente = false
                    self.vue.load(URLRequest(url: accueil))
                } else {
                    self.attendre()
                }
            }
        }.resume()
    }

    func attendre() {
        essais += 1
        var detail = "Il prépare son tableau de bord."
        if essais >= 4 && !lanceEssaye {  // 6 s sans réponse : on le lance, sauf s'il tourne déjà (lancer.command…)
            lanceEssaye = true
            if jervisTourne() {
                detail = "Il charge encore ses modèles."
            } else {
                let app = URL(fileURLWithPath: dossier + "/Jervis.app")
                if FileManager.default.fileExists(atPath: app.path) {
                    NSWorkspace.shared.openApplication(at: app, configuration: NSWorkspace.OpenConfiguration())
                    detail = "Je le lance."
                } else {
                    detail = "Lance-le d'abord (Jervis.app dans \(dossier))."
                }
            }
        } else if essais >= 40 {
            detail = "Toujours rien : regarde l'icône de \(prenom) en haut à droite de l'écran."
        }
        if !enAttente || essais % 4 == 0 {
            enAttente = true
            vue.loadHTMLString(attente.replacingOccurrences(of: "__DETAIL__", with: detail), baseURL: nil)
        }
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) { self.sonder() }
    }

    func jervisTourne() -> Bool {
        let p = Process()
        p.executableURL = URL(fileURLWithPath: "/usr/bin/pgrep")
        p.arguments = ["-f", "python -m jervis"]
        p.standardOutput = FileHandle.nullDevice
        p.standardError = FileHandle.nullDevice
        do { try p.run() } catch { return false }
        p.waitUntilExit()
        return p.terminationStatus == 0
    }

    // Ne reste dans la fenêtre que le tableau et les Réglages de ce Steve-ci ; le reste part dans ton navigateur.
    func dedans(_ url: URL) -> Bool {
        url.scheme == "http" && url.host == "127.0.0.1" && url.port == port && pagesDedans.contains(url.path.isEmpty ? "/" : url.path)
    }

    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction,
                 decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let url = action.request.url else { return decisionHandler(.cancel) }
        if url.scheme == "about" || dedans(url) {
            return decisionHandler(action.targetFrame == nil ? .cancel : .allow)
        }
        if action.targetFrame?.isMainFrame == false && url.scheme == "blob" {  // un aperçu interne à la page
            return decisionHandler(.allow)
        }
        if ["http", "https", "mailto", "tel", "facetime", "maps"].contains(url.scheme ?? "") {
            NSWorkspace.shared.open(url)
        }
        decisionHandler(.cancel)
    }

    // Un lien target="_blank" : jamais de seconde fenêtre ici, il part dans ton navigateur.
    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration,
                 for action: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let url = action.request.url, ["http", "https", "mailto", "tel", "maps"].contains(url.scheme ?? "") {
            NSWorkspace.shared.open(url)
        }
        return nil
    }

    // Steve s'arrête pendant que la fenêtre est ouverte (⌘R, une page qui ne vient pas) : on l'attend.
    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
        if (error as NSError).code == NSURLErrorCancelled { return }
        essais = 0
        attendre()
    }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { sonder() }

    @available(macOS 12.0, *)
    func webView(_ webView: WKWebView, requestMediaCapturePermissionFor origin: WKSecurityOrigin,
                 initiatedByFrame frame: WKFrameInfo, type: WKMediaCaptureType,
                 decisionHandler: @escaping (WKPermissionDecision) -> Void) {
        decisionHandler(.deny)  // le micro du Mac est à Steve, pas à la page
    }

    func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) {
        let a = NSAlert()
        a.messageText = message
        a.addButton(withTitle: "OK")
        a.beginSheetModal(for: fenetre) { _ in completionHandler() }
    }

    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
        let a = NSAlert()
        a.messageText = message
        a.addButton(withTitle: "OK")
        a.addButton(withTitle: "Annuler")
        a.beginSheetModal(for: fenetre) { completionHandler($0 == .alertFirstButtonReturn) }
    }

    func webView(_ webView: WKWebView, runJavaScriptTextInputPanelWithPrompt prompt: String, defaultText: String?,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (String?) -> Void) {
        let a = NSAlert()
        a.messageText = prompt
        let champ = NSTextField(frame: NSRect(x: 0, y: 0, width: 280, height: 24))
        champ.stringValue = defaultText ?? ""
        a.accessoryView = champ
        a.addButton(withTitle: "OK")
        a.addButton(withTitle: "Annuler")
        a.beginSheetModal(for: fenetre) { completionHandler($0 == .alertFirstButtonReturn ? champ.stringValue : nil) }
    }

    // « Joindre un fichier » sur le tableau : le panneau d'ouverture du Mac.
    func webView(_ webView: WKWebView, runOpenPanelWith parameters: WKOpenPanelParameters,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping ([URL]?) -> Void) {
        let panneau = NSOpenPanel()
        panneau.allowsMultipleSelection = parameters.allowsMultipleSelection
        panneau.canChooseDirectories = false
        panneau.beginSheetModal(for: fenetre) { completionHandler($0 == .OK ? panneau.urls : nil) }
    }

    @objc func recharger() { essais = 0; vue.reload(); if enAttente { sonder() } }
    @objc func tailleReelle() { vue.pageZoom = 1 }
    @objc func agrandir() { vue.pageZoom = min(3, vue.pageZoom + 0.1) }
    @objc func reduire() { vue.pageZoom = max(0.5, vue.pageZoom - 0.1) }
    @objc func ouvrirReglages() { montrer(); vue.load(URLRequest(url: accueil.appendingPathComponent("reglages"))) }
    @objc func ouvrirTableau() { montrer(); if !enAttente { vue.load(URLRequest(url: accueil)) } }

    func construireMenus() {
        let barre = NSMenu()
        func menu(_ titre: String, _ elements: [NSMenuItem]) {
            let porteur = NSMenuItem()
            let m = NSMenu(title: titre)
            elements.forEach(m.addItem)
            porteur.submenu = m
            barre.addItem(porteur)
        }
        func el(_ titre: String, _ action: Selector?, _ touche: String = "",
                _ mods: NSEvent.ModifierFlags = .command, cible: AnyObject? = nil) -> NSMenuItem {
            let e = NSMenuItem(title: titre, action: action, keyEquivalent: touche)
            e.keyEquivalentModifierMask = mods
            e.target = cible
            return e
        }
        menu(prenom, [
            el("À propos de \(prenom)", #selector(NSApplication.orderFrontStandardAboutPanel(_:))),
            .separator(),
            el("Réglages…", #selector(ouvrirReglages), ",", cible: self),
            .separator(),
            el("Masquer \(prenom)", #selector(NSApplication.hide(_:)), "h"),
            el("Masquer les autres", #selector(NSApplication.hideOtherApplications(_:)), "h", [.command, .option]),
            el("Tout afficher", #selector(NSApplication.unhideAllApplications(_:))),
            .separator(),
            el("Quitter \(prenom)", #selector(NSApplication.terminate(_:)), "q"),
        ])
        menu("Édition", [
            el("Annuler", Selector(("undo:")), "z"),
            el("Rétablir", Selector(("redo:")), "z", [.command, .shift]),
            .separator(),
            el("Couper", #selector(NSText.cut(_:)), "x"),
            el("Copier", #selector(NSText.copy(_:)), "c"),
            el("Coller", #selector(NSText.paste(_:)), "v"),
            el("Tout sélectionner", #selector(NSText.selectAll(_:)), "a"),
        ])
        menu("Présentation", [
            el("Recharger", #selector(recharger), "r", cible: self),
            .separator(),
            el("Taille réelle", #selector(tailleReelle), "0", cible: self),
            el("Agrandir", #selector(agrandir), "+", cible: self),
            el("Réduire", #selector(reduire), "-", cible: self),
            .separator(),
            el("Plein écran", #selector(NSWindow.toggleFullScreen(_:)), "f", [.command, .control]),
        ])
        let fenetres = [
            el("Placer dans le Dock", #selector(NSWindow.performMiniaturize(_:)), "m"),
            el("Réduire/agrandir", #selector(NSWindow.performZoom(_:))),
            el("Fermer", #selector(NSWindow.performClose(_:)), "w"),
            .separator(),
            el("Tableau de bord", #selector(ouvrirTableau), "1", cible: self),
        ]
        menu("Fenêtre", fenetres)
        NSApp.mainMenu = barre
        NSApp.windowsMenu = barre.items.last?.submenu
    }
}

let app = NSApplication.shared
let delegue = Delegue()
app.delegate = delegue
app.setActivationPolicy(.regular)
app.run()
