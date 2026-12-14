# ElevenLabs text to speech

A small Python command line tool that lists the voices on your ElevenLabs account and turns text into an mp3. Tested with Norwegian and Ukrainian text and the `eleven_multilingual_v2` model.

Part of the CMO Studio integrations catalog. MIT licensed. Python 3.12, standard library only.

## When to use it

You need a voiceover for a short video, an audio version of a text or a phone message, and you want it from a script instead of the website. We use it to add Norwegian and Ukrainian voices to short product videos.

## Setup

1. Make an ElevenLabs account and an API key: https://elevenlabs.io > your profile > API keys.
2. Copy `.env.example` to `.env`, fill in `ELEVENLABS_API_KEY`, then load it: `set -a; source .env; set +a`.

## Run locally

```bash
python tts.py voices --language no --limit 10      # find a voice id
python tts.py voices --search Anna
python tts.py say --file samples/no.txt --voice VOICE_ID --out no.mp3
python tts.py say --file samples/uk.txt --voice VOICE_ID --out uk.mp3
python -m unittest                                  # fake server, no key needed
```

Listen to the result and compare voices before you spend characters on a long text: each voice has a `preview` link in the list.

## Notes on languages

- `eleven_multilingual_v2` works out the language from the text, so write the text in the language you want. The `language_code` field is not sent because ElevenLabs says it is not supported for this model.
- `--language` on `voices` filters the list by language; check the voice's preview in Norwegian or Ukrainian yourself, a voice listed for a language can still sound foreign to a native ear.
- Output is `mp3_44100_128`. Some formats need a paid tier (see the docs).
- Defaults: stability 0.45, similarity 0.8, style 0.25, speaker boost on. Lower stability sounds more lively, higher sounds more even. Change them with `--stability`, `--similarity` and `--style`.
- Every character of text uses your plan's quota, also in tests. Keep test texts short.

## Deploy on CMO Studio

This is a command line tool, not a web app, so it has no Deploy button. Browse the template gallery at https://studio.cmopartners.co/templates/ . To use it inside a CMO Studio project, copy `tts.py` (or only the `speak` function) into your app, set `ELEVENLABS_API_KEY` in the project settings, and call it from server code.

## For AI agents

- Files to adapt: `tts.py` (functions `list_voices` and `speak` are the reusable parts). `samples/` has one short text per language.
- Set `ELEVENLABS_API_KEY` in CMO Studio with `request_env_values` (the person pastes it, you never see it), then check with `list_env`. Optional: `ELEVENLABS_VOICE_ID`, `ELEVENLABS_MODEL`.
- Pitfalls:
  - Never ship the key to the browser. Generate audio on the server, store the mp3 in Storage and give the page the file link.
  - Characters are billed. Cache the mp3 by hash of text and voice so the same sentence is not generated twice.
  - Do not clone or imitate a real person's voice without their written permission.
  - If `voices` returns 401, the key is wrong or lacks the permission; create a new key.

## Docs this example is written from

- Text to speech endpoint (`POST /v1/text-to-speech/{voice_id}`, `xi-api-key`, `output_format`, `model_id`, `voice_settings`, `language_code` note): https://elevenlabs.io/docs/api-reference/text-to-speech/convert
- Voice search (`GET /v2/voices`, `search`, `language`, `category`, `page_size`, `next_page_token`): https://elevenlabs.io/docs/api-reference/voices/search

## Credit

Built by CMO Partners. **Used in:** [Badstueshop](https://badstueshop.no/).
