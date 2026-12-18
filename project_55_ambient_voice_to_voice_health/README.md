# Project 55 — Low-Latency Voice-to-Voice Health Interaction Lab

**Status: asynchronous turn orchestration and incremental TTS frame output implemented; full-duplex low-latency streaming is not implemented.**

## Implemented

- Replaceable ASR, text-generation and TTS provider contracts.
- Explicit recording/processing consent gate.
- Safety-policy check between transcription and text generation.
- Human-review escalation for clinical-decision requests or missing evidence.
- Model response must pass citation and clinical-language screening before any TTS frame is emitted.
- Incremental TTS output-frame events; transient audio bytes are not persisted.
- Async provider tests and synthetic benchmark.

## Run

```bash
python -m pytest -q project_55_ambient_voice_to_voice_health/tests
python -m project_55_ambient_voice_to_voice_health.benchmark
```

## Not implemented / release gates

ASR currently receives a complete chunk list and completes before text generation; the language model also returns a complete response. Therefore this is not end-to-end streaming ASR→LLM→TTS. No quantization, speculative decoding, interruption barge-in, jitter buffer, packet-loss recovery, hardware benchmark or latency reduction is claimed. Next gates: streaming ASR and model tokens, interruption/cancellation tests, bounded buffers, network shaping, p50/p95 first-audio and end-to-end latency, and on-device resource profiling.

**Safety boundary:** not a clinical decision-support system; clinical prompts are escalated.
