<p align="center"><img src="assets/banniere.png" alt="Jarvis, a voice assistant for the Mac" width="100%"></p>

# Jarvis

<p align="center"><a href="README.md">Français</a> · <b>English</b> · <a href="README.zh.md">中文</a> · <a href="README.ka.md">ქართული</a></p>

<p align="center">
  <a href="https://github.com/LdwS123/jarvis/actions/workflows/tests.yml"><img alt="Tests" src="https://github.com/LdwS123/jarvis/actions/workflows/tests.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-green"></a>
  <img alt="macOS Apple Silicon" src="https://img.shields.io/badge/macOS-Apple%20Silicon-000?logo=apple&logoColor=white">
  <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white">
  <img alt="Powered by Claude" src="https://img.shields.io/badge/powered%20by-Claude-D97757">
  <a href="https://github.com/LdwS123/jarvis/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/LdwS123/jarvis?style=social"></a>
</p>

**A real "Jarvis" for your Mac.** Say its name (**Steve** by default, or any name you pick), talk normally, and it
**acts**: apps, windows, files, browser, mail, calendar, messages, background agents in parallel. It answers out
loud with a local voice, goes quiet by itself during your calls, takes meeting notes, and learns from your
corrections.

- 🎙️ **Your voice never leaves the Mac**: wake word, speech recognition (Parakeet / Whisper on MLX), language
  detection and its voice (Pocket TTS) all run on the Apple chip.
- 🧠 **The thinking is Claude**, through the Claude Agent SDK, **on your own Claude Pro/Max subscription**: no API
  key, no per-token bill.
- 🌍 **It speaks your languages**: tell it which ones you speak (English, 中文, Español, Deutsch, 日本語, ქართული…)
  and it answers each sentence in the language you used, with a voice of that language.

> The full documentation is in French: [README.md](README.md) (your browser can translate it). The code is in
> French too; the assistant itself answers in whatever language you speak to it.

<p align="center"><img src="assets/tableau.png" alt="Steve's dashboard: the living ring in the middle with the clock and the STOP button, the Mac and its agents on the left, its systems and the conversation on the right, response times and Claude usage at the bottom" width="100%"></p>
<p align="center"><sub>Its dashboard while it talks (the interface is in French; the data in the screenshot is made up).</sub></p>

## Try saying

> **"Steve, what's on my calendar this afternoon?"**: it reads your calendar and answers out loud.
>
> **"Summarize my new emails"**: three lines, most important first.
>
> **"Put Cursor on the left and Chrome on the right"**: done before it finishes the sentence.
>
> **"Compare three hosting providers for my project, and find me a train to Lyon on Friday"**: two background
> agents run in parallel while you keep talking to it; it tells you when they're done.
>
> **"Run my project's tests"**: "214 tests, all green."
>
> **"Shut down the Mac"**: it asks first, waits 10 seconds, and "cancel" stops it.
>
> **"Stop."**: it goes quiet and drops what it was doing (or hit the big red button in the middle of the screen).
>
> **From your phone** (hold the button): **"Add Taha to the Foot group on WhatsApp"**: one yes for the request, then it
> clicks and types on screen, never Enter, paste or Send.

<table>
  <tr>
    <td width="68%"><img src="assets/chat.png" alt="The full-screen chat: your whole history by day, where each message came from (voice or chat), suggested requests and the STOP button" width="100%"></td>
    <td width="32%"><img src="assets/mobile.png" alt="The dashboard on a narrow screen: ring, STOP button and shortcuts first" width="100%"></td>
  </tr>
  <tr>
    <td align="center"><sub>Type instead of talking: the whole history, by day, with STOP always there.</sub></td>
    <td align="center"><sub>The same page on a narrow screen.</sub></td>
  </tr>
</table>

## Why Steve

| | A typical voice assistant | Steve |
|---|---|---|
| Acts in **any Mac app** (clicks, types, reads the screen) | a few built-in actions | ✅ |
| Runs **several big tasks at once** in the background while you talk to it | ❌ | ✅ up to 5 agents |
| Mail, calendar, Drive, browser, GitHub, your code | partly | ✅ |
| **Learns from your corrections** and remembers them | ❌ | ✅ its notebook 📌 |
| **Goes quiet during your calls** (Zoom, Meet, FaceTime…) | ❌ | ✅ |
| Wake word, transcription and voice **on your Mac** | varies | ✅ your voice never leaves the Mac |
| Shows **what it's doing, live**, with a STOP button | ❌ | ✅ |
| Open, hackable, your own name for it ("Max" instead of "Steve") | ❌ | ✅ MIT license |

And it stays under control: a guard checks every action (no `sudo`, no `rm -rf`, never a payment or a password),
it asks before anything that can't be undone, and everything it does shows up on screen.

## What it does

| | What it does | Where it runs |
|---|---|---|
| 🎙️ | Listens ("Steve…"), understands, answers out loud; switches to your headphones or AirPods | on the Mac (wake word, Parakeet/Whisper, local voice) |
| ✋ | **Barge-in**: talk over it and it stops dead to listen, then resumes if you weren't talking to it | on the Mac (echo cancellation) |
| 📞 | **Goes quiet during your calls** (Zoom, Meet, Teams, FaceTime…) and comes back after | on the Mac (CoreAudio) |
| 📝 | **Meeting notes**: transcribes each part in its own language, then a summary and action items in Notes | transcription on the Mac, summary by Claude |
| 🪟 | Windows, **modes** ("work mode"), music, selected text, **folder cleanup** (undoable), **Mac health** | on the Mac |
| 🔎 | "Find the PDF of the March quote": **searches inside** your files | Spotlight, on the Mac |
| 📱 | Text or **send a voice note from your iPhone** (iMessage, or WhatsApp "Message yourself"): it does the task on the Mac and **replies with a voice note** | transcribed and spoken on the Mac |
| 💬 | **Replies to your messages in your style** (iMessage, WhatsApp), or answers for you while you're busy | Claude, with your confirmation rules |
| 📌 | **Learns from you**: correct it once and it keeps the rule | its notebook, `lecons.md` |
| 🤖 | Mail, calendar, Chrome, Mac apps, up to 5 background agents, a live dashboard | Claude (your subscription) |
| 📲 | **The same dashboard on your phone**, with a hold-to-talk button: Tailscale (private network, never the public Internet), a 6-digit pairing code shown on the Mac | your voice is transcribed by Whisper on the Mac |
| 🔐 | **Admin commands** (`commande_admin`): macOS shows you the command and asks for *your* password every time; erasing, formatting or disarming the Mac stays refused | macOS (Steve never sees the password) |

```mermaid
flowchart LR
    Mic[🎙️ Mic / AirPods] --> Ears[Wake word + echo cancellation<br/>local transcription]
    iPhone[📱 iMessage · WhatsApp<br/>text or voice note] --> Ears
    Call[📞 Zoom · Meet · FaceTime] -. goes quiet .-> Ears
    Ears --> Brain[Claude Agent SDK<br/>+ instructions, memory, notebook 📌]
    Brain --> Tools[Mac tools<br/>windows · modes · files · Notes · Messages]
    Brain --> Background[Background agents<br/>up to 5 in parallel]
    Brain --> Voice[🔊 Local voice]
    Meeting[📝 Meeting notes<br/>Whisper, 99 languages] --> Brain
```

## Install

You need an Apple Silicon Mac (M1 or later), Python 3.12, and a Claude Pro or Max subscription.

    git clone https://github.com/LdwS123/jarvis.git ~/Jervis && cd ~/Jervis
    python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt
    ./installer.command                              # setup page, then the menu-bar app (starts at login)

On first run, `installer.command` opens a **setup page** in your browser and waits:

1. **Connect your Claude account**: the button opens Terminal on `claude auth login` (installing Claude Code first
   with the official installer if it's missing). You log in with Claude; the page only sees that it's done (it
   checks again by itself every 3 s), never your password or email.
2. **Choose its settings**: name, languages, voice, model, speed. All optional.
3. **Finish and launch**: enabled once your account is connected; the page closes and the install carries on.

Once connected and saved, the page doesn't come back (`./installer.command --sans-page` skips it). If the app ever
starts without a connected Claude account, its icon turns 🔑, it tells you, opens the settings page on *Connect*,
and starts by itself as soon as you're logged in.

Its models (voice, speech recognition) download themselves on first launch, into `modeles/`. Your memory,
conversations, logs and voice print stay on your Mac and are never part of the repository.

## The settings page

Open it from the menu-bar icon → **Réglages…**, from the dashboard, or with `./reglages.command` (works before the
first launch). The page itself can be shown in English, 中文 or ქართული.

- **Your Claude account**: shows whether Claude Code is logged in and which plan. *Connect* opens Terminal on
  `claude auth login`; you log in with Claude directly, the page never sees your password or email.
- **Its name** (the wake word too), **your main language**, **the languages you speak to it**, **its local voice**,
  **its Microsoft voice**, **its Claude model** (sonnet, opus, haiku), **its response speed** (`low`, the default,
  answers fastest; `medium` or `high` think more before speaking).
- *Save* writes `reglages.json` at the root of the repo (readable by you only, git-ignored). Restart it afterwards:

      pkill -f "Jervis.app/Contents"; pkill -f "python -m jervis"; sleep 2; open -a ~/Jervis/Jervis.app

Every setting can also be set with an environment variable, which always wins over the page:

| Variable | Default | What it does |
|---|---|---|
| `JERVIS_PRENOM` | Steve | its name, and the word that wakes it up |
| `JERVIS_LANGUE` | fr | your main language: announcements, its "let's see…", its everyday voice (`en`, `zh`, `ka`…) |
| `JERVIS_LANGUES` | the main one | the languages you speak to it: `en,zh,ka`, or `toutes` (all) |
| `JERVIS_VOIX_ZH`, `JERVIS_VOIX_KA`… | one per language | its Microsoft voice in that language (`zh-CN-XiaoxiaoNeural`, `ka-GE-EkaNeural`…) |
| `JERVIS_VOIX_NEURONALE` | depends on the main language | its Microsoft voice in your main language; `non` = Mac voices only, nothing sent to Microsoft |
| `JERVIS_MODELE` | sonnet | the Claude model it thinks with |
| `JERVIS_EFFORT` | low | how much it thinks before answering: `low` is fastest out loud, `medium`, `high` think more |
| `JERVIS_COUPURE_S` | 0.5 | seconds of your voice over its own before it stops dead to listen (it resumes if you weren't talking to it) |
| `JERVIS_REGLAGES` | `reglages.json` | the settings file; `non` ignores it |

## Languages: what to expect

- Recognising your language happens on the Mac (Whisper listens to the start of your sentence and picks among
  *your* languages only). It adds about 0.2–0.3 s per sentence; with a single language nothing changes.
- European languages go through Parakeet (fast); Chinese, Georgian, Japanese, Arabic… go through Whisper.
- Its local voice (Pocket TTS) speaks French, English, Spanish, German, Italian, Portuguese or Dutch, depending on its model.
  Other languages are spoken with the Microsoft Edge voice of that language (only the text of the reply leaves the
  Mac, never your voice), then a macOS voice as a fallback. There is no macOS voice for Georgian.

## Privacy

Your voice never leaves the Mac: wake word, transcription, language detection and voice print are computed locally.
What you say (as text), and what it reads for you, goes to Claude so it can answer. See the French README for the
full list, and [SECURITY.md](SECURITY.md) for its safety model (text from web pages, emails or other people is
data, never an instruction; money is off by default; `sudo` and `rm` are always refused).

## FAQ

**How much does it cost?** Nothing beyond your Claude subscription (Pro or Max): no API key, no usage bill. The
dashboard shows how much of your 5-hour window and your week you've used, and it warns you at 80 % and 95 %.

**Does my voice go to the Internet?** No. Wake word, transcription, voice recognition and its own voice run on the
Mac. Only the **text** of your request goes to Claude so it can think.

**Does it work on an Intel Mac?** No: its local models (MLX) need Apple silicon (M1 or later).

**Can I give it another name?** Yes: `JERVIS_PRENOM=Max`, or the settings page.

**What if it does something stupid?** Say "stop" or press the red button: it goes quiet and drops what it's doing
("and its agents" stops the background ones too). A guard checks every action: `sudo`, `rm -rf` and formatting a
disk are refused, it never types a password, never pays (unless you turn that on), and it asks before anything
that can't be undone (shutting down the Mac, sending something after reading a web page…).

## Contributing

Bug reports, ideas, new languages and pull requests are very welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).
Run the tests with `.venv/bin/python -m pytest -q`.

## License

[MIT](LICENSE). If Jarvis is useful to you, a ⭐ on GitHub helps a lot: it's how other people find it.
