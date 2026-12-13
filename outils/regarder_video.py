#!/usr/bin/env python3
"""Regarde une vraie vidéo (image + son) avec Gemini et répond à une question.

Usage : regarder_video.py VIDEO "question" [modele]
La clé GEMINI_API_KEY est lue dans ~/Jervis/.env (jamais affichée).
"""
import json
import mimetypes
import os
import sys
import time
import urllib.request

ENV = os.path.expanduser("~/Jervis/.env")
BASE = "https://generativelanguage.googleapis.com"


def cle():
    for ligne in open(ENV, encoding="utf-8"):
        if ligne.startswith("GEMINI_API_KEY="):
            return ligne.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("GEMINI_API_KEY introuvable dans ~/Jervis/.env")


def requete(url, donnees=None, entetes=None, methode=None):
    req = urllib.request.Request(url, data=donnees, headers=entetes or {}, method=methode)
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read(), dict(r.headers)


def envoyer(chemin, k):
    taille = os.path.getsize(chemin)
    mime = mimetypes.guess_type(chemin)[0] or "video/mp4"
    meta = json.dumps({"file": {"display_name": os.path.basename(chemin)}}).encode()
    _, h = requete(
        f"{BASE}/upload/v1beta/files",
        meta,
        {
            "x-goog-api-key": k,
            "X-Goog-Upload-Protocol": "resumable",
            "X-Goog-Upload-Command": "start",
            "X-Goog-Upload-Header-Content-Length": str(taille),
            "X-Goog-Upload-Header-Content-Type": mime,
            "Content-Type": "application/json",
        },
        "POST",
    )
    url = h.get("X-Goog-Upload-URL") or h.get("x-goog-upload-url")
    corps, _ = requete(
        url,
        open(chemin, "rb").read(),
        {
            "Content-Length": str(taille),
            "X-Goog-Upload-Offset": "0",
            "X-Goog-Upload-Command": "upload, finalize",
        },
        "POST",
    )
    return json.loads(corps)["file"]


def attendre(f, k):
    nom = f["name"]
    while f.get("state") == "PROCESSING":
        time.sleep(3)
        corps, _ = requete(f"{BASE}/v1beta/{nom}", None, {"x-goog-api-key": k})
        f = json.loads(corps)
    if f.get("state") != "ACTIVE":
        sys.exit(f"Fichier non utilisable : {f.get('state')}")
    return f


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    video, question = sys.argv[1], sys.argv[2]
    modele = sys.argv[3] if len(sys.argv) > 3 else "gemini-2.5-flash"
    k = cle()
    f = attendre(envoyer(video, k), k)
    corps = json.dumps(
        {
            "contents": [
                {
                    "parts": [
                        {"file_data": {"mime_type": f["mimeType"], "file_uri": f["uri"]}},
                        {"text": question},
                    ]
                }
            ]
        }
    ).encode()
    rep, _ = requete(
        f"{BASE}/v1beta/models/{modele}:generateContent",
        corps,
        {"x-goog-api-key": k, "Content-Type": "application/json"},
        "POST",
    )
    data = json.loads(rep)
    for c in data.get("candidates", []):
        for p in c.get("content", {}).get("parts", []):
            print(p.get("text", ""))


if __name__ == "__main__":
    main()
