#!/usr/bin/env python3
"""ElevenLabs text to speech from the command line. Python 3.12, standard library only.

  python tts.py voices [--search NAME] [--language no] [--category premade] [--limit 20]
  python tts.py say "Hei! Dette er en test." --voice VOICE_ID --out hei.mp3
  python tts.py say --file samples/uk.txt --voice VOICE_ID --out uk.mp3

Key from the environment: ELEVENLABS_API_KEY (see .env.example).
Docs: https://elevenlabs.io/docs/api-reference/text-to-speech/convert
      https://elevenlabs.io/docs/api-reference/voices/search
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API = os.environ.get("ELEVENLABS_BASE_URL", "https://api.elevenlabs.io").rstrip("/")


def api_key() -> str:
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        sys.exit("ELEVENLABS_API_KEY is not set (see .env.example)")
    return key


def request(path: str, body: dict | None = None, raw: bool = False):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        API + path, data=data, method="POST" if data is not None else "GET",
        headers={"xi-api-key": api_key(), "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            content = resp.read()
            return content if raw else json.loads(content)
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="ignore")[:500]
        sys.exit(f"ElevenLabs {e.code}: {detail}")


def list_voices(search: str | None, language: str | None, category: str | None, limit: int) -> list[dict]:
    """GET /v2/voices. Pages with next_page_token until `limit` voices are collected."""
    voices, token = [], None
    while len(voices) < limit:
        query = {"page_size": min(100, limit - len(voices)), "include_total_count": "false"}
        if search:
            query["search"] = search
        if language:
            query["language"] = language
        if category:
            query["category"] = category
        if token:
            query["next_page_token"] = token
        page = request("/v2/voices?" + urllib.parse.urlencode(query))
        voices += page.get("voices", [])
        token = page.get("next_page_token")
        if not page.get("has_more") or not token:
            break
    return voices[:limit]


def speak(text: str, voice_id: str, model: str, stability: float, similarity: float, style: float) -> bytes:
    """POST /v1/text-to-speech/{voice_id}. The language is detected from the text.

    `language_code` is not sent: the docs say eleven_multilingual_v2 does not support it.
    """
    body = {
        "text": text,
        "model_id": model,
        "voice_settings": {"stability": stability, "similarity_boost": similarity, "style": style, "use_speaker_boost": True},
    }
    return request(f"/v1/text-to-speech/{urllib.parse.quote(voice_id)}?output_format=mp3_44100_128", body, raw=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    v = sub.add_parser("voices", help="list voices available to your account")
    v.add_argument("--search", help="matches name, description, labels and category")
    v.add_argument("--language", help="language filter, e.g. no or uk (what the voice is verified for)")
    v.add_argument("--category", choices=["premade", "cloned", "generated", "professional"])
    v.add_argument("--limit", type=int, default=20)

    s = sub.add_parser("say", help="turn text into an mp3")
    s.add_argument("text", nargs="?", help="the text to speak (or use --file)")
    s.add_argument("--file", help="read the text from a UTF-8 file")
    s.add_argument("--voice", default=os.environ.get("ELEVENLABS_VOICE_ID", ""), help="voice id (or ELEVENLABS_VOICE_ID)")
    s.add_argument("--out", default="speech.mp3")
    s.add_argument("--model", default=os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2"))
    s.add_argument("--stability", type=float, default=0.45)
    s.add_argument("--similarity", type=float, default=0.8)
    s.add_argument("--style", type=float, default=0.25)

    a = ap.parse_args()
    if a.cmd == "voices":
        for x in list_voices(a.search, a.language, a.category, a.limit):
            langs = ",".join(sorted({(l.get("language") or "") for l in x.get("verified_languages") or []})) or "-"
            labels = " ".join(f"{k}={v}" for k, v in (x.get("labels") or {}).items())
            print(f"{x['voice_id']}  {x.get('name', '')[:28]:28}  {x.get('category', ''):12} langs={langs}  {labels}")
            if x.get("preview_url"):
                print(f"    preview: {x['preview_url']}")
        return

    text = open(a.file, encoding="utf-8").read().strip() if a.file else (a.text or "").strip()
    if not text:
        sys.exit("Give the text as an argument or with --file")
    if not a.voice:
        sys.exit("Give --voice VOICE_ID (or set ELEVENLABS_VOICE_ID). List voices with: python tts.py voices")
    audio = speak(text, a.voice, a.model, a.stability, a.similarity, a.style)
    with open(a.out, "wb") as f:
        f.write(audio)
    print(f"{a.out}: {len(audio)} bytes, {len(text)} characters spoken")


if __name__ == "__main__":
    main()
