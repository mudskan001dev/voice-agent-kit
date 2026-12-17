# Real-time AI Voice Agent Kit 🎙️⚡
> Production-grade, low-latency live voice web agent powered by Google Cloud Vertex AI (Gemini 2.5 Flash STT + Gemini 3.8 Flash TTS).

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-brightgreen.svg)
![Latency](https://img.shields.io/badge/latency-sub--second-orange.svg)

## 🌟 Why this Kit?
Most AI voice implementations rely on complex webs of Twilio, Deepgram, and ElevenLabs — resulting in **$0.15 - $0.30 per minute bills** and brittle WebSocket pipelines.

This kit eliminates third-party markups by connecting your web browser directly to Google Cloud Vertex AI Gemini Flash models:
- **Direct Multimodal STT:** Streams audio straight to Gemini Flash without expensive speech-to-text middlemen.
- **Natural Voice Synthesis:** Uses native Gemini Flash TTS (`gemini-3.8-flash-tts`) with realistic human voices (Sulafat, Aoede, etc.).
- **Zero Heavy Dependencies:** Runs on standard Python with built-in HTTP handling or FastAPI.
- **Minimal Cost:** Less than **$0.005 per turn** (~95% cheaper than traditional voice stacks).

---

## ⚡ Quickstart

### 1. Prerequisites
- Python 3.10+
- `ffmpeg` installed on your system (`sudo apt install ffmpeg` or `brew install ffmpeg`)
- Google Cloud Project with Vertex AI API enabled and `gcloud auth application-default login`

### 2. Setup
```bash
git clone https://github.com/ravi-choudhary9708/voice-agent-kit.git
cd voice-agent-kit

cp .env.example .env
# Edit .env with your GCP_PROJECT_ID
```

### 3. Run
```bash
python3 server.py
```
Open your browser at `http://localhost:8085` and click **Start Voice Call**!

---

## 📁 Architecture

```text
[ Browser Web Audio ]
        │  (16kHz WebM / Audio Worklet)
        ▼
[ Python Voice Server (server.py) ]
        │  (Convert & Volume Filter via FFmpeg)
        ├─────────────────────────────┐
        ▼                             ▼
[ Gemini 2.5 Flash STT ]     [ Gemini 3.8 Flash TTS ]
(Multimodal Understanding)   (Human Speech Synthesis)
        │                             │
        └─────────────────────────────┘
        │
        ▼ (Streaming Audio Payload)
[ Browser Live Speaker Playback ]
```

---

## ⚙️ Configuration (.env)

| Variable | Default | Description |
|---|---|---|
| `PORT` | `8085` | Web server port |
| `GCP_PROJECT_ID` | Required | Your Google Cloud project ID |
| `GCP_REGION` | `global` | Vertex AI API endpoint region |
| `VOICE_NAME` | `Sulafat` | Voice persona (`Sulafat`, `Aoede`, `Puck`, `Charon`) |
| `SYSTEM_PROMPT` | Friendly Assistant | Core system instruction for the agent |

---

## 📜 License
MIT License. Built with passion by Ravi Choudhary & Adya.
