# Project 28 — Multilingual Speech-to-Text & Text-to-Speech Pipeline

**Status:** Provider-neutral speech integration boundary and text evaluation implemented; no audio engine is bundled or run.

Provides ASR/TTS adapter contracts, fail-closed readiness, a script-profile hint (not language identification), explicit missing-engine behavior, and WER/CER evaluation against supplied reference/hypothesis text. Benchmark output uses synthetic text pairs only. Run `python -m pytest -q project_28_multilingual_speech_pipeline/tests` and `python -m project_28_multilingual_speech_pipeline.benchmark`.

No audio files are transcribed or synthesized in CI. Language codes and text examples are illustrative, not a representative Amharic/Afaan Oromoo benchmark. Production requires approved engine/model licensing, local data-residency review, native-speaker validation, noise/accent testing, latency and device measurements, and human fallback. WER/CER do not measure meaning or safety.
