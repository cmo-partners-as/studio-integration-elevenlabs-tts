"""python -m unittest : runs against a fake ElevenLabs server, no key and no network needed."""
import json
import os
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

seen = {}


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        seen["get"] = self.path
        seen["key"] = self.headers.get("xi-api-key")
        body = json.dumps({"voices": [{"voice_id": "v1", "name": "Anna", "category": "premade", "labels": {"gender": "female"},
                                       "verified_languages": [{"language": "no"}]}], "has_more": False}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(body)

    def do_POST(self):
        seen["post"] = self.path
        seen["body"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.send_response(200); self.send_header("Content-Type", "audio/mpeg"); self.end_headers(); self.wfile.write(b"ID3fake")


server = HTTPServer(("127.0.0.1", 0), Fake)
threading.Thread(target=server.serve_forever, daemon=True).start()
os.environ["ELEVENLABS_BASE_URL"] = f"http://127.0.0.1:{server.server_port}"
os.environ["ELEVENLABS_API_KEY"] = "test-key"
import tts  # noqa: E402


class Tests(unittest.TestCase):
    def test_voices_query(self):
        voices = tts.list_voices("Anna", "no", None, 5)
        self.assertEqual(voices[0]["voice_id"], "v1")
        self.assertIn("/v2/voices?", seen["get"])
        self.assertIn("search=Anna", seen["get"])
        self.assertIn("language=no", seen["get"])
        self.assertEqual(seen["key"], "test-key")

    def test_speak_body_has_no_language_code(self):
        audio = tts.speak("Hei", "v1", "eleven_multilingual_v2", 0.45, 0.8, 0.25)
        self.assertEqual(audio, b"ID3fake")
        self.assertEqual(seen["post"], "/v1/text-to-speech/v1?output_format=mp3_44100_128")
        self.assertEqual(seen["body"]["model_id"], "eleven_multilingual_v2")
        self.assertNotIn("language_code", seen["body"])


if __name__ == "__main__":
    unittest.main()
