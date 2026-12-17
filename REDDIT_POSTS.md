# Reddit & Hacker News Distribution Package: Voice Agent Kit

---

## 🟧 Hacker News: Show HN

**Title:**
> Show HN: Voice Agent Kit – Sub-second realtime voice assistant in Python with Gemini Flash

**URL:**
> https://github.com/mudskan001dev/voice-agent-kit

**First Comment (by OP):**
```text
Hey HN,

We got frustrated with how expensive and brittle modern conversational voice stacks have become. Chaining Twilio + Deepgram + OpenAI + ElevenLabs easily costs $0.25+/min and introduces 2–3s round-trip latency across all the network hops.

We built Voice Agent Kit: a lightweight, zero-middleman Python starter kit that streams browser audio directly to Google Cloud Vertex AI / Gemini Flash models.

Key features:
- Sub-second end-to-end latency (< 900ms) over clean WebSockets.
- Drops cost to < $0.005 per conversation turn (no ElevenLabs or Twilio markups).
- Clean dark-mode Web Audio API frontend with live glowing orb visualizer.
- Native neural voices (Sulafat, Aoede, Puck) with continuous audio turn support.

The repo is fully open source (MIT):
https://github.com/mudskan001dev/voice-agent-kit

Would love feedback on the audio pipeline and latency optimizations!
```

---

## 🤖 Reddit: r/Python

**Title:**
> [P] I built a sub-second realtime AI Voice Agent kit in Python using Gemini Flash (Zero Twilio / ElevenLabs bills)

**Post Body:**
```markdown
Hey everyone!

Building voice assistants usually requires gluing together 4 different services (Twilio, Deepgram for STT, an LLM, and ElevenLabs for TTS). Beyond the $0.20 - $0.30 per minute price tag, chaining these APIs introduces annoying 2-3 second delays.

I wanted something dead simple, fast, and inexpensive, so I built **Voice Agent Kit** in pure Python (FastAPI + WebSockets):

- **Architecture:** Browser Web Audio -> WebSocket -> Gemini 2.5 Flash STT/LLM -> Gemini 3.8 Flash Neural TTS -> Browser.
- **Latency:** Sub-second (< 900ms) total turn-around.
- **Cost:** ~$0.005 per turn, cutting SaaS costs by over 80%.
- **Frontend:** Pure HTML/JS with glowing audio orb animation (zero React/Node build steps needed).

GitHub Repo: https://github.com/mudskan001dev/voice-agent-kit

It's completely open source. Feel free to clone, run locally with `uvicorn server:app`, and let me know what you think!
```

---

## 🚀 Reddit: r/SideProject

**Title:**
> Tired of $0.25/min voice agent stacks, I open-sourced a sub-second Voice Agent Starter Kit in Python

**Post Body:**
```markdown
Hey r/SideProject!

If you've ever tried adding an AI voice agent to your project, you know the pain:
1. Connecting Deepgram + OpenAI + ElevenLabs WebSocket proxies is painful.
2. The bill skyrockets as soon as real users test it.

I built an open-source starter kit that talks directly to Gemini Flash models via Python WebSockets. It gets end-to-end voice latency under 1 second and costs virtually pennies to run.

Check it out on GitHub: https://github.com/mudskan001dev/voice-agent-kit

Looking for feedback on what features to add next (tool calling? telephony integration?)!
```

---

## ⚡ Reddit: r/FastAPI

**Title:**
> Real-time streaming voice agent server built with FastAPI WebSockets & Gemini Flash

**Post Body:**
```markdown
Hi all!

Sharing a minimal FastAPI backend architecture for sub-second, two-way audio streaming:

- Accepts raw WebM/PCM chunks over WebSocket.
- Streams to Gemini Flash for unified speech processing.
- Streams back neural audio without blocking the event loop.

Code & setup instructions: https://github.com/mudskan001dev/voice-agent-kit

Hope this helps anyone building real-time audio apps on FastAPI!
```
