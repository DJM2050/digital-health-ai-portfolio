# Project 53 — Ethiopian Low-Resource ASR Adaptation Lab

**Status: transcript evaluation, audio metadata validation and local CTC inference adapter implemented; no ASR model fine-tuning claimed.** No audio is processed in CI.

## Implemented

- Amharic (`am`), Afaan Oromoo (`om`) and Tigrinya (`ti`) transcript normalization and WER/CER.
- Audio manifest validation for consent, sample rate, channel count, duration, speaker identity and SHA-256.
- Language-specific score reports use corpus-level micro WER/CER and also report macro-averaged utterance WER to expose weighting differences.
- Optional Hugging Face CTC adapter that loads processor/model from a local directory only; it never downloads weights.
- Synthetic-text benchmark and tests.

## Run

```bash
python -m pytest -q project_53_ethiopian_asr_finetune/tests
python -m project_53_ethiopian_asr_finetune.benchmark
```

For optional local inference, install [requirements-inference.txt](requirements-inference.txt), prepare a local CTC checkpoint and use `LocalCTCASR` from `local_provider.py`.

## Not implemented / release gates

No Whisper, SeamlessM4T or MMS fine-tuning run; no representative Amharic/Oromo/Tigrinya speech corpus; no accent/dialect or code-switch benchmark; no actual audio model result. The adapter is CTC-oriented and is not a universal wrapper for every Whisper/Seamless architecture. A usable training run requires licensed/consented speech, transcript adjudication, speaker-disjoint partitions, hardware profiling and independent language review.

**Evidence boundary:** the current WER/CER fixture scores text pairs, not ASR model performance.
