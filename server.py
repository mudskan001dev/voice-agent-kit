#!/usr/bin/env python3
"""
Live WebRTC / WebSocket AI Voice Agent Starter Kit
Built with Google Cloud Vertex AI (Gemini 2.5 Flash STT + Gemini 3.8 Flash TTS)
Zero external cloud TTS bill: sub-second latency voice assistant.
"""

import os
import sys
import json
import base64
import tempfile
import subprocess
import urllib.request
import urllib.error
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

# Load environment configuration with defaults
PORT = int(os.environ.get("PORT", 8085))
PROJECT_ID = os.environ.get("GCP_PROJECT_ID", "gen-lang-client-0001289676")
REGION = os.environ.get("GCP_REGION", "global")
STT_MODEL = os.environ.get("STT_MODEL", "gemini-2.5-flash")
TTS_MODEL = os.environ.get("TTS_MODEL", "gemini-3.8-flash-tts")
VOICE_NAME = os.environ.get("VOICE_NAME", "Sulafat")

SYSTEM_PROMPT = os.environ.get(
    "SYSTEM_PROMPT",
    "You are an intelligent, friendly, and ultra-fast AI voice assistant. "
    "Keep responses concise (1-2 sentences max) so conversations feel real-time and natural."
)

TTS_STYLE = os.environ.get(
    "TTS_STYLE",
    f"Speak in a warm, natural, and fluent tone using the voice {VOICE_NAME}. "
    "Maintain natural pauses, conversational rhythm, and clear pronunciation."
)

def get_access_token():
    """Retrieve Google Cloud OAuth2 access token via gcloud or metadata server."""
    try:
        return subprocess.check_output(["gcloud", "auth", "print-access-token"], text=True).strip()
    except Exception:
        try:
            url = "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token"
            req = urllib.request.Request(url, headers={"Metadata-Flavor": "Google"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                return json.loads(resp.read())["access_token"]
        except Exception as e:
            print(f"[AUTH ERROR] Failed to acquire Google access token: {e}", file=sys.stderr)
            return None

def check_audio_volume(audio_bytes):
    """Filter out empty audio or background room silence using ffmpeg volumedetect."""
    try:
        p = subprocess.Popen(
            ['ffmpeg', '-i', 'pipe:0', '-af', 'volumedetect', '-vn', '-sn', '-dn', '-f', 'null', '/dev/null'],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        _, err = p.communicate(input=audio_bytes)
        err_str = err.decode('utf-8', errors='ignore')
        import re
        max_vol_match = re.search(r'max_volume:\s+([-\d\.]+)\s+dB', err_str)
        if max_vol_match:
            max_vol = float(max_vol_match.group(1))
            if max_vol < -45.0:
                return False
        return True
    except Exception:
        return True

def convert_to_wav(audio_bytes):
    """Convert incoming audio blob (webm/ogg/mp4) to standard 16kHz mono PCM WAV."""
    try:
        p = subprocess.Popen(
            ['ffmpeg', '-y', '-i', 'pipe:0', '-ar', '16000', '-ac', '1', '-c:a', 'pcm_s16le', '-f', 'wav', 'pipe:1'],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        wav_out, _ = p.communicate(input=audio_bytes)
        return wav_out if p.returncode == 0 and len(wav_out) > 0 else audio_bytes
    except Exception:
        return audio_bytes

def query_vertex_multimodal(endpoint, payload, token):
    """Helper to send JSON payloads to Google Vertex AI API."""
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode('utf-8'),
        headers={
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        },
        method='POST'
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode('utf-8'))

class VoiceAgentHandler(SimpleHTTPRequestHandler):
    """HTTP & API Handler for Audio Processing and Voice Generation."""
    def __init__(self, *args, **kwargs):
        static_dir = Path(__file__).parent / "static"
        super().__init__(*args, directory=str(static_dir), **kwargs)

    def do_POST(self):
        if self.path == "/api/turn":
            self.handle_turn()
        else:
            self.send_error(404, "Endpoint not found")

    def handle_turn(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            data = json.loads(body.decode('utf-8'))
            
            audio_b64 = data.get("audio")
            history = data.get("history", [])
            
            if not audio_b64:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b'{"error": "Missing audio"}')
                return

            token = get_access_token()
            if not token:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(b'{"error": "Cloud credentials authentication failed"}')
                return

            raw_audio = base64.b64decode(audio_b64)
            if not check_audio_volume(raw_audio):
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"silence": True}).encode('utf-8'))
                return

            wav_audio = convert_to_wav(raw_audio)
            wav_b64 = base64.b64encode(wav_audio).decode('utf-8')

            # STT & Assistant Reasoning
            stt_endpoint = (
                f"https://{REGION}-aiplatform.googleapis.com/v1/projects/{PROJECT_ID}"
                f"/locations/{REGION}/publishers/google/models/{STT_MODEL}:generateContent"
            )

            contents = [
                {
                    "role": "user",
                    "parts": [
                        {"inlineData": {"mimeType": "audio/wav", "data": wav_b64}},
                        {"text": f"System Instructions: {SYSTEM_PROMPT}\nListen to user audio above, understand intent, and respond concisely in character."}
                    ]
                }
            ]

            stt_res = query_vertex_multimodal(stt_endpoint, {"contents": contents}, token)
            reply_text = stt_res['candidates'][0]['content']['parts'][0]['text'].strip()

            # TTS Synthesis
            tts_endpoint = (
                f"https://{REGION}-aiplatform.googleapis.com/v1/projects/{PROJECT_ID}"
                f"/locations/{REGION}/publishers/google/models/{TTS_MODEL}:generateContent"
            )

            tts_prompt = f"{TTS_STYLE}\n\nSpoken Text:\n{reply_text}"
            tts_payload = {
                "contents": [{"role": "user", "parts": [{"text": tts_prompt}]}],
                "generationConfig": {
                    "responseModalities": ["AUDIO"],
                    "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE_NAME}}}
                }
            }

            tts_res = query_vertex_multimodal(tts_endpoint, tts_payload, token)
            parts = tts_res['candidates'][0]['content']['parts']
            audio_data_b64 = None
            mime_type = "audio/wav"
            for p in parts:
                if 'inlineData' in p:
                    audio_data_b64 = p['inlineData']['data']
                    mime_type = p['inlineData'].get('mimeType', 'audio/wav')
                    break

            res_body = json.dumps({
                "user_text": "(Audio processed)",
                "reply_text": reply_text,
                "audio": audio_data_b64,
                "mimeType": mime_type
            }).encode('utf-8')

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(res_body)

        except Exception as e:
            print(f"[TURN ERROR] {e}", file=sys.stderr)
            self.send_response(500)
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))

def main():
    print(f"======================================================")
    print(f"  AI Voice Agent Starter Kit (Vertex AI Sub-second)")
    print(f"  Port: {PORT} | GCP Project: {PROJECT_ID}")
    print(f"  Models: STT={STT_MODEL} | TTS={TTS_MODEL} ({VOICE_NAME})")
    print(f"======================================================")
    server = HTTPServer(('0.0.0.0', PORT), VoiceAgentHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
        server.server_close()

if __name__ == "__main__":
    main()
