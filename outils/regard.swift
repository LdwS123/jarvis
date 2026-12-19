// Le regard de Steve : l'écran principal en vidéo continue (ScreenCaptureKit), lu au fil de l'eau par l'OCR
// d'Apple (Vision), sur le Mac. Aucune image n'est gardée : seule la dernière reste le temps d'être lue, et seul
// son texte sort, une ligne JSON à chaque fois que le texte, l'app ou le titre de la fenêtre change :
//   {"t": 1766100000.1, "app": "Safari", "titre": "Mon PEA", "textes": [{"s": "Rechercher", "x": 512, "y": 88, "l": 90, "h": 18}]}
// x, y, l, h : en points de l'écran, depuis le coin en haut à gauche (ceux d'un clic).
//
// Léger pour pouvoir rester ouvert en continu :
// - macOS ne livre une image que quand l'écran change, avec les rectangles qui ont changé : seules ces bandes
//   sont relues (l'écran entier seulement au changement d'app, après un grand changement, ou une fois par minute) ;
// - un curseur qui clignote, une lettre tapée : on attend d'en avoir un peu plus (1,5 s au plus) ;
// - une zone qui bouge sans que son texte change (une vidéo, une animation) est ignorée 20 s ;
// - deux allures : « actif » (pendant que vous parlez, une lecture toutes les `pas` s au plus) et « calme »
//   (le reste du temps, toutes les 2 s au plus).
// Ce que Steve écrit sur son entrée : « actif », « calme », « lis » (relire tout l'écran tout de suite). Il
// s'arrête tout seul quand Steve ferme son entrée.
// Usage : regard <pas en secondes> <precis 0|1> [échelle, 1 par défaut] [actif|calme]
// Sans l'autorisation « Enregistrement de l'écran » : une ligne {"erreur": "…"} puis il s'arrête.

import AppKit
import CoreMedia
import Foundation
import ScreenCaptureKit
import Vision

setvbuf(stdout, nil, _IOLBF, 0)

func sortir(_ objet: [String: Any]) {
    if let donnees = try? JSONSerialization.data(withJSONObject: objet),
       let ligne = String(data: donnees, encoding: .utf8) {
        print(ligne)
    }
}

let arguments = CommandLine.arguments
let pasActif = arguments.count > 1 ? max(0.2, Double(arguments[1]) ?? 0.5) : 0.5
let precis = arguments.count > 2 ? arguments[2] != "0" : true
let echelleVoulue = arguments.count > 3 ? min(2.0, max(0.5, Double(arguments[3]) ?? 1.0)) : 1.0
let pasCalme = max(2.0, pasActif * 4)
let calmeAuDepart = arguments.count > 4 && arguments[4] == "calme"

let PETIT_CHANGEMENT: CGFloat = 300   // points² : un curseur, une lettre
let ATTENTE_PETIT = 1.5               // secondes avant de relire un petit changement seul
let COMPLETE_TOUTES = 60.0            // l'écran entier relu au moins une fois par minute (s'il bouge)

extension CGRect {
    var aire: CGFloat { isNull ? 0 : width * height }
}

struct Mot {
    let s: String
    let r: CGRect  // en points, depuis le coin en haut à gauche de l'écran
}

struct Bruit {
    var zone: CGRect
    var fois: Int
    var jusqua: Date?
}

final class Regard: NSObject, SCStreamOutput, SCStreamDelegate {
    var flux: SCStream?
    let file = DispatchQueue(label: "regard.images")
    // Tout ce qui suit n'est touché que dans `file`.
    var pas = calmeAuDepart ? pasCalme : pasActif
    var origine = CGPoint.zero
    var largeur: CGFloat = 1
    var hauteur: CGFloat = 1
    var echelle: CGFloat = 1
    var image: CVPixelBuffer?
    var aRelire: [CGRect] = []
    var depuis: Date?
    var dernierLu = Date.distantPast
    var derniereComplete = Date.distantPast
    var mots: [Mot] = []
    var app = ""
    var titre = ""
    var dernierEnvoi = ""
    var prevu = false
    var bruit: [Bruit] = []

    func demarrer() async {
        do {
            let contenu = try await SCShareableContent.excludingDesktopWindows(false, onScreenWindowsOnly: true)
            guard let ecran = contenu.displays.first(where: { $0.displayID == CGMainDisplayID() })
                    ?? contenu.displays.first else {
                sortir(["erreur": "aucun écran visible (le Mac dort, ou il manque l'autorisation Enregistrement de l'écran)"])
                exit(2)
            }
            let conf = SCStreamConfiguration()
            conf.width = Int(CGFloat(ecran.width) * echelleVoulue)
            conf.height = Int(CGFloat(ecran.height) * echelleVoulue)
            conf.minimumFrameInterval = CMTime(seconds: min(pasActif, 0.5), preferredTimescale: 600)
            conf.queueDepth = 4
            conf.showsCursor = false
            conf.pixelFormat = kCVPixelFormatType_32BGRA
            file.sync {
                origine = ecran.frame.origin
                largeur = ecran.frame.width
                hauteur = ecran.frame.height
                echelle = CGFloat(conf.width) / max(1, ecran.frame.width)
            }
            let flux = SCStream(filter: SCContentFilter(display: ecran, excludingWindows: []), configuration: conf,
                                delegate: self)
            try flux.addStreamOutput(self, type: .screen, sampleHandlerQueue: file)
            try await flux.startCapture()
            self.flux = flux
            sortir(["pret": true, "largeur": Double(ecran.frame.width), "hauteur": Double(ecran.frame.height)])
        } catch {
            sortir(["erreur": "\(error.localizedDescription)"])
            exit(2)
        }
    }

    func stream(_ stream: SCStream, didStopWithError error: Error) {
        sortir(["erreur": "\(error.localizedDescription)"])
        exit(3)
    }

    // ── chaque image livrée : on note seulement ce qui a changé ──
    func stream(_ stream: SCStream, didOutputSampleBuffer tampon: CMSampleBuffer, of type: SCStreamOutputType) {
        guard type == .screen, tampon.isValid,
              let infos = CMSampleBufferGetSampleAttachmentsArray(tampon, createIfNecessary: false)
                as? [[SCStreamFrameInfo: Any]],
              let brut = infos.first?[.status] as? Int, SCFrameStatus(rawValue: brut) == .complete,
              let pixels = CMSampleBufferGetImageBuffer(tampon) else { return }
        image = pixels
        let e = echelle
        let sales = ((infos.first?[.dirtyRects] as? [NSDictionary]) ?? [])
            .compactMap { CGRect(dictionaryRepresentation: $0) }
            .map { CGRect(x: $0.minX / e, y: $0.minY / e, width: $0.width / e, height: $0.height / e) }
        let maintenant = Date()
        bruit.removeAll { $0.jusqua.map { $0 < maintenant } ?? false }
        let ecran = CGRect(x: 0, y: 0, width: largeur, height: hauteur)
        let utiles = (sales.isEmpty ? [ecran] : sales).filter { r in
            !bruit.contains { $0.jusqua != nil && $0.zone.intersection(r).aire >= r.aire * 0.8 }
        }
        if utiles.isEmpty { return }
        aRelire += utiles
        if depuis == nil { depuis = maintenant }
        planifier()
    }

    func echeance() -> Date {
        var quand = dernierLu.addingTimeInterval(pas)
        if aRelire.reduce(0, { $0 + $1.aire }) < PETIT_CHANGEMENT, let d = depuis {
            quand = max(quand, d.addingTimeInterval(ATTENTE_PETIT))
        }
        return quand
    }

    func planifier() {
        guard !prevu else { return }
        prevu = true
        file.asyncAfter(deadline: .now() + max(0, echeance().timeIntervalSinceNow)) { [self] in
            prevu = false
            if aRelire.isEmpty { return }
            if echeance().timeIntervalSinceNow > 0.01 {
                planifier()
                return
            }
            lire(forcee: false)
        }
    }

    func commande(_ mot: String) {
        switch mot {
        case "actif":
            pas = pasActif
            if !aRelire.isEmpty { planifier() }
        case "calme":
            pas = pasCalme
        case "lis":
            lire(forcee: true)
        default:
            break
        }
    }

    // ── lire : les bandes qui ont changé, ou tout l'écran ──
    func lire(forcee: Bool) {
        guard let image else { return }
        let maintenant = Date()
        dernierLu = maintenant
        let zones = aRelire
        aRelire = []
        depuis = nil
        var devant = ("", "")
        DispatchQueue.main.sync { devant = Regard.premierPlan() }
        let ecran = CGRect(x: 0, y: 0, width: largeur, height: hauteur)
        let bandes = Regard.bandes(zones, mots: mots, ecran: ecran)
        if forcee || devant.0 != app || mots.isEmpty || bandes.reduce(0, { $0 + $1.aire }) > ecran.aire * 0.5
            || maintenant.timeIntervalSince(derniereComplete) > COMPLETE_TOUTES {
            mots = ocr(image, zone: ecran)
            derniereComplete = maintenant
            bruit.removeAll()
        } else {
            for bande in bandes {
                let avant = mots.filter { $0.r.intersects(bande) }.map(\.s).sorted()
                let lus = ocr(image, zone: bande)
                mots.removeAll { $0.r.intersects(bande) }
                mots += lus
                noterBruit(zones.filter { $0.intersects(bande) }, change: avant != lus.map(\.s).sorted())
            }
        }
        (app, titre) = devant
        envoyer(forcee)
    }

    /// Les rectangles changés, étendus à toute la largeur (une ligne de texte n'est jamais coupée en deux) et
    /// aux mots déjà lus qu'ils touchent, puis fusionnés quand ils se touchent.
    static func bandes(_ zones: [CGRect], mots: [Mot], ecran: CGRect) -> [CGRect] {
        var fusion: [CGRect] = []
        for zone in zones.sorted(by: { $0.minY < $1.minY }) {
            var b = CGRect(x: 0, y: zone.minY - 6, width: ecran.width, height: zone.height + 12)
            for mot in mots where mot.r.intersects(b) {
                b = b.union(CGRect(x: 0, y: mot.r.minY - 2, width: ecran.width, height: mot.r.height + 4))
            }
            if let derniere = fusion.last, b.minY <= derniere.maxY + 10 {
                fusion[fusion.count - 1] = derniere.union(b)
            } else {
                fusion.append(b)
            }
        }
        return fusion.map { $0.intersection(ecran) }.filter { !$0.isNull && $0.height >= 4 }
    }

    /// Une zone qui change sans que son texte change, trois fois de suite : une vidéo, une animation. Ignorée 20 s.
    func noterBruit(_ sales: [CGRect], change: Bool) {
        guard let zone = sales.reduce(nil as CGRect?, { $0?.union($1) ?? $1 }) else { return }
        if change {
            bruit.removeAll { $0.zone.intersects(zone) }
            return
        }
        if let i = bruit.firstIndex(where: { $0.zone.intersection(zone).aire >= min($0.zone.aire, zone.aire) * 0.5 }) {
            bruit[i].zone = bruit[i].zone.union(zone)
            bruit[i].fois += 1
            if bruit[i].fois >= 3 && bruit[i].jusqua == nil {
                bruit[i].jusqua = Date().addingTimeInterval(20)
            }
        } else {
            bruit.append(Bruit(zone: zone, fois: 1, jusqua: nil))
            if bruit.count > 20 { bruit.removeFirst() }
        }
    }

    func ocr(_ image: CVPixelBuffer, zone: CGRect) -> [Mot] {
        let requete = VNRecognizeTextRequest()
        requete.recognitionLevel = precis ? .accurate : .fast
        requete.recognitionLanguages = ["fr-FR", "en-US"]
        requete.usesLanguageCorrection = precis
        // Vision compte de 0 à 1, depuis le coin en bas à gauche, et rend ses boîtes relatives à cette zone.
        let roi = CGRect(x: zone.minX / largeur, y: 1 - zone.maxY / hauteur,
                         width: zone.width / largeur, height: zone.height / hauteur)
        requete.regionOfInterest = roi
        do {
            try VNImageRequestHandler(cvPixelBuffer: image, options: [:]).perform([requete])
        } catch {
            return []
        }
        var lus: [Mot] = []
        for observation in requete.results ?? [] {
            guard let candidat = observation.topCandidates(1).first else { continue }
            let b = observation.boundingBox
            let x = roi.minX + b.minX * roi.width
            let y = roi.minY + b.minY * roi.height
            let l = b.width * roi.width
            let h = b.height * roi.height
            lus.append(Mot(s: candidat.string,
                           r: CGRect(x: x * largeur, y: (1 - y - h) * hauteur, width: l * largeur, height: h * hauteur)))
        }
        return lus
    }

    /// L'app au premier plan et le titre de sa fenêtre (« Mon PEA – Boursorama »).
    static func premierPlan() -> (String, String) {
        guard let appli = NSWorkspace.shared.frontmostApplication else { return ("", "") }
        var titre = ""
        if let fenetres = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID)
            as? [[String: Any]] {
            for f in fenetres where (f[kCGWindowOwnerPID as String] as? Int32) == appli.processIdentifier
                && (f[kCGWindowLayer as String] as? Int) == 0 {
                if let nom = f[kCGWindowName as String] as? String, !nom.isEmpty {
                    titre = nom
                    break
                }
            }
        }
        return (appli.localizedName ?? "", titre)
    }

    func envoyer(_ forcee: Bool) {
        let tries = mots.sorted { ($0.r.minY, $0.r.minX) < ($1.r.minY, $1.r.minX) }
        let empreinte = ([app, titre] + tries.map(\.s)).joined(separator: "\u{1}")
        if !forcee && empreinte == dernierEnvoi { return }
        dernierEnvoi = empreinte
        sortir(["t": Date().timeIntervalSince1970, "app": app, "titre": titre,
                "textes": tries.map { m -> [String: Any] in
                    ["s": m.s,
                     "x": Double((origine.x + m.r.minX).rounded()),
                     "y": Double((origine.y + m.r.minY).rounded()),
                     "l": Double(m.r.width.rounded()),
                     "h": Double(m.r.height.rounded())]
                }])
    }
}

let regard = Regard()
Thread.detachNewThread {
    while let ligne = readLine() {
        let mot = ligne.trimmingCharacters(in: .whitespaces)
        regard.file.async { regard.commande(mot) }
    }
    exit(0)  // Steve ferme l'entrée (ou s'arrête) : on s'arrête aussi
}
Task { await regard.demarrer() }
RunLoop.main.run()
