# Project 54 — Ethiopian Multilingual TTS Adaptation Lab

**Status: synthesis request and voice-consent controls plus a local Coqui adapter implemented; no TTS training or audio generation claimed.**

## Implemented

- Request validation for Amharic, Afaan Oromoo and Tigrinya.
- Consent/provenance-aware WAV manifest and Coqui LJSpeech metadata preparation for a single-speaker, single-language VITS-compatible experiment.
- Optional local Coqui training invocation requires a user-supplied local config, local checkpoint/licence approval, exact sample-rate and local dataset path checks; it does not download model weights.
- Separate generic and cloned-voice paths.
- Explicit speaker-reference and consent gates for voice cloning.
- Optional Coqui TTS adapter requiring local model/config files; no automatic model download.
- Deterministic request benchmark and tests.

## Run

```bash
python -m pytest -q project_54_ethiopian_tts_finetune/tests
python -m project_54_ethiopian_tts_finetune.benchmark
```

## Not implemented / release gates

No training run, trained VITS adapter or XTTS fine-tuning, voice quality claim, streaming audio, speaker embedding evaluation or low-resource intelligibility result. The optional training command currently supports Coqui LJSpeech-compatible single-speaker VITS recipes only; it is not a generic XTTS training pipeline. Model/language support must be verified for the exact local checkpoint. Voice cloning requires explicit, purpose-specific and revocable consent; voice samples must not be published unless licensed and approved. Measure intelligibility, pronunciation, speaker similarity where appropriate, real-time factor and end-to-end latency on specified hardware before making performance claims.

**Evidence boundary:** an adapter and consent gate do not demonstrate that an Ethiopian-language TTS model works.
