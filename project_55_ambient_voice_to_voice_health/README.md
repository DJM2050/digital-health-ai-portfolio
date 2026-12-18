# Project 55 — Low-Latency Voice-to-Voice Health Interaction Lab

**Status: bounded WebSocket audio transport, consent and demo-token checks, safety-gated orchestration and incremental TTS frame output implemented.** ASR and text generation remain request/response; this is not full-duplex real-time voice AI.

## Implemented

- WebSocket session protocol: start, bounded binary audio chunks, audio end, cancellation and streamed output frames.
- Per-session explicit processing consent and demo bearer token checked with constant-time comparison.
- Optional WSS enforcement for non-loopback clients; local cleartext is permitted only for loopback development.
- Browser Origin allowlist, evidence-ID shape/size validation, total session duration and TTS frame-size limits.
- Chunk and total byte limits to bound memory consumption.
- Provider timeouts and non-sensitive error reporting.
- ASR transcript is checked by Project 62 before text generation.
- Generated response must pass citation and clinical-language screening before any TTS frame is emitted.
- Audio frames are streamed as binary WebSocket messages; raw audio is not persisted by the application.
- Test coverage for consent, authentication, bounds, timeouts, clinical request escalation and unsafe model output.

## Run

```bash
export PROJECT55_DEMO_TOKEN="replace-with-a-local-demo-secret"
python -m pytest -q project_55_ambient_voice_to_voice_health/tests
uvicorn project_55_ambient_voice_to_voice_health.api:app --host 127.0.0.1 --port 8055
```

A client must send a JSON start message with `event=start`, explicit `language` (`en`, `am` or `om`), `consent_confirmed=true`, and the demo token; then send binary audio chunks and a JSON `audio_end` event. The default ASR/text/TTS providers are intentionally unconfigured. Inject real local providers through `create_app` for a controlled experiment. There is no external model endpoint configured in the default app.

## Not implemented / release gates

- Audio is buffered in bounded memory then passed to a complete-request ASR provider; incremental ASR decoding and true bidirectional token/audio streaming are not implemented.
- No audio codec validation, sample-rate conversion, VAD, jitter buffer, barge-in, streaming cancellation within an active provider, network quality adaptation or offline queue.
- No real ASR, LLM or TTS provider is configured by default.
- No quantization, speculative decoding, hardware benchmark or latency-reduction claim.
- Demo token is not OIDC/JWT, identity federation or production device/user authorization. Production must terminate TLS, configure trusted browser origins, rotate credentials and use a managed identity provider.
- No physical device, browser microphone or mobile client acceptance testing.

Measure first-audio latency, end-to-end p50/p95, real-time factor, packet loss, interruption recovery and device/network resources before claiming low-latency performance. Clinical decision requests and unsupported evidence must be escalated or abstained; the pattern rules are not clinical validation.
