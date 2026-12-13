#!/usr/bin/env python3
"""comparer_images.py REF MIENNE "question" [modele] : Gemini compare deux images."""
import base64, json, sys, urllib.request, os
k=[l.split("=",1)[1].strip().strip('"\'') for l in open(os.path.expanduser("~/Jervis/.env")) if l.startswith("GEMINI_API_KEY")][0]
m=sys.argv[4] if len(sys.argv)>4 else "gemini-3-flash-preview"
def part(p): return {"inline_data":{"mime_type":"image/png","data":base64.b64encode(open(p,"rb").read()).decode()}}
body={"contents":[{"parts":[{"text":"Image 1 = REFERENCE. Image 2 = ma copie. "+sys.argv[3]},part(sys.argv[1]),part(sys.argv[2])]}]}
r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",json.dumps(body).encode(),{"x-goog-api-key":k,"Content-Type":"application/json"})
print(json.load(urllib.request.urlopen(r,timeout=300))["candidates"][0]["content"]["parts"][0]["text"])
