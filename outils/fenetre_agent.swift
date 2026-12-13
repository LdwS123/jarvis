// La petite fenêtre flottante d'un agent de fond : toujours au premier plan, sur tous les bureaux, déplaçable et
// redimensionnable, discrète (ni Dock ni ⌘Tab). Elle montre http://127.0.0.1:<port>/fenetre (jervis/fenetre.html) :
// les étapes de l'agent au fil de l'eau, et un champ pour lui envoyer une consigne. Le bouton micro lance la dictée
// du Mac dans ce champ (la dictée de macOS : pas besoin d'accès au micro pour cette app).
// Fabriquée et lancée par Steve (jervis/tableau.py, construire_fenetre) ; à la main :
//   swiftc -framework AppKit -framework WebKit -o fenetre outils/fenetre_agent.swift && ./fenetre 8765
import AppKit
import WebKit

let port = CommandLine.arguments.dropFirst().compactMap { Int($0) }.first ?? 8765
let adresse = URL(string: "http://127.0.0.1:\(port)/fenetre")!
let fond = NSColor(red: 0.055, green: 0.055, blue: 0.051, alpha: 1)  // #0E0E0D, comme le tableau de bord

let attente = """
<!doctype html><meta charset="utf-8"><style>html,body{margin:0;height:100%;background:#0E0E0D;color:#8E897F;
font:12px -apple-system,system-ui,sans-serif;display:flex;align-items:center;justify-content:center}</style>
<div>Steve ne répond pas encore… je réessaie.</div>
"""

final class Panneau: NSPanel {
    override var canBecomeKey: Bool { true }   // pour taper dans le champ
}

final class Delegue: NSObject, NSApplicationDelegate, WKNavigationDelegate, WKScriptMessageHandler, WKUIDelegate {
    var fenetre: Panneau!
    var vue: WKWebView!

    func applicationDidFinishLaunching(_ notification: Notification) {
        let reglage = WKWebViewConfiguration()
        reglage.websiteDataStore = .default()   // l'agent choisi est retenu d'une fois à l'autre
        reglage.userContentController.add(self, name: "dictee")
        vue = WKWebView(frame: .zero, configuration: reglage)
        vue.navigationDelegate = self
        vue.uiDelegate = self
        vue.setValue(false, forKey: "drawsBackground")
        let ecran = NSScreen.main?.visibleFrame ?? NSRect(x: 0, y: 0, width: 1440, height: 900)
        fenetre = Panneau(contentRect: NSRect(x: ecran.maxX - 440, y: ecran.minY + 40, width: 420, height: 360),
                          styleMask: [.titled, .closable, .resizable, .utilityWindow],  // sa barre fine : on la tire
                          backing: .buffered, defer: false)
        fenetre.title = "Agent"
        fenetre.titlebarAppearsTransparent = true
        fenetre.appearance = NSAppearance(named: .darkAqua)
        fenetre.backgroundColor = fond
        fenetre.level = .floating                     // toujours devant, même devant Edits
        fenetre.collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary]
        fenetre.hidesOnDeactivate = false
        fenetre.isFloatingPanel = true
        fenetre.isMovableByWindowBackground = true
        fenetre.minSize = NSSize(width: 280, height: 200)
        fenetre.isReleasedWhenClosed = false
        fenetre.contentView = vue
        fenetre.setFrameAutosaveName("FenetreAgent")   // sa place et sa taille retenues
        construireMenus()
        montrer()
        charger()
    }

    func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows: Bool) -> Bool {
        montrer()   // Steve la redemande (« open -a ») : on la remontre, sans en ouvrir une deuxième
        return true
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }

    func montrer() {
        fenetre.orderFrontRegardless()
        fenetre.makeKey()
    }

    func charger() { vue.load(URLRequest(url: adresse, cachePolicy: .reloadIgnoringLocalCacheData)) }

    func patienter() {
        vue.loadHTMLString(attente, baseURL: nil)
        DispatchQueue.main.asyncAfter(deadline: .now() + 3) { self.charger() }
    }

    // Le bouton micro de la page : la dictée du Mac, dans le champ (que la page vient de mettre au point).
    func userContentController(_ controleur: WKUserContentController, didReceive message: WKScriptMessage) {
        guard message.name == "dictee" else { return }
        NSApp.activate(ignoringOtherApps: true)
        fenetre.makeKeyAndOrderFront(nil)
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.15) {
            NSApp.sendAction(Selector(("startDictation:")), to: nil, from: nil)
        }
    }

    // Ne reste ici que la fenêtre de ce Steve-ci ; tout autre lien part dans le navigateur.
    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction,
                 decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let url = action.request.url else { return decisionHandler(.cancel) }
        if url.scheme == "about" || (url.scheme == "http" && url.host == "127.0.0.1" && url.port == port
                                     && url.path == "/fenetre") {
            return decisionHandler(.allow)
        }
        if ["http", "https"].contains(url.scheme ?? "") { NSWorkspace.shared.open(url) }
        decisionHandler(.cancel)
    }

    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration,
                 for action: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let url = action.request.url, ["http", "https"].contains(url.scheme ?? "") { NSWorkspace.shared.open(url) }
        return nil
    }

    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
        if (error as NSError).code != NSURLErrorCancelled { patienter() }
    }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { charger() }

    @available(macOS 12.0, *)
    func webView(_ webView: WKWebView, requestMediaCapturePermissionFor origin: WKSecurityOrigin,
                 initiatedByFrame frame: WKFrameInfo, type: WKMediaCaptureType,
                 decisionHandler: @escaping (WKPermissionDecision) -> Void) {
        decisionHandler(.deny)   // le micro du Mac est à Steve ; ici, c'est la dictée de macOS
    }

    @objc func recharger() { charger() }

    // Un menu minimal : copier-coller dans le champ, recharger, fermer, et la dictée (fn fn marche aussi).
    func construireMenus() {
        let barre = NSMenu()
        func menu(_ titre: String, _ elements: [NSMenuItem]) {
            let porteur = NSMenuItem()
            let m = NSMenu(title: titre)
            elements.forEach(m.addItem)
            porteur.submenu = m
            barre.addItem(porteur)
        }
        func el(_ titre: String, _ action: Selector?, _ touche: String = "", cible: AnyObject? = nil) -> NSMenuItem {
            let e = NSMenuItem(title: titre, action: action, keyEquivalent: touche)
            e.target = cible
            return e
        }
        menu("Agent", [el("Recharger", #selector(recharger), "r", cible: self),
                       el("Fermer", #selector(NSWindow.performClose(_:)), "w"),
                       el("Quitter", #selector(NSApplication.terminate(_:)), "q")])
        menu("Édition", [el("Annuler", Selector(("undo:")), "z"),
                         el("Couper", #selector(NSText.cut(_:)), "x"),
                         el("Copier", #selector(NSText.copy(_:)), "c"),
                         el("Coller", #selector(NSText.paste(_:)), "v"),
                         el("Tout sélectionner", #selector(NSText.selectAll(_:)), "a"),
                         el("Dicter", Selector(("startDictation:")))])
        NSApp.mainMenu = barre
    }
}

let app = NSApplication.shared
let delegue = Delegue()
app.delegate = delegue
app.setActivationPolicy(.accessory)
app.run()
