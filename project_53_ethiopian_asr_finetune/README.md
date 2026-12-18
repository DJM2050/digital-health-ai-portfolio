# Project 53 — Ethiopian Low-Resource ASR Adaptation Lab

**Status: transcript evaluation, audio metadata validation and local CTC inference adapter implemented; no ASR model fine-tuning claimed.** No audio is processed in CI.

## Implemented

- Amharic (`am`), Afaan Oromoo (`om`) and Tigrinya (`ti`) transcript normalization and WER/CER.
- Audio manifest validation for consent, sample rate, channel count, duration, speaker identity and SHA-256.
- Language-specific score reports use corpus-level micro WER/CER and also report macro-averaged utterance WER to expose weighting differences.
- Optional Hugging Face CTC inference adapter that loads model files locally only.
- Optional local-only CTC fine-tuning entry point for compatible Wav2Vec2/MMS-style models, with audio file checksum, consent/licence, transcript, and speaker-disjoint validation.
- Synthetic-text benchmark and tests.

## Run

```bash
python -m pytest -q project_53_ethiopian_asr_finetune/tests
python -m project_53_ethiopian_asr_finetune.benchmark
```

For optional local inference, install [requirements-inference.txt](requirements-inference.txt), prepare a local CTC checkpoint and use `LocalCTCASR` from `local_provider.py`. For optional local CTC training, install [requirements-training.txt](requirements-training.txt) and supply distinct, licensed/consented train and validation JSONL manifests with `audio_path`, `text`, `language`, `speaker_id`, `consent_status=approved` and `source_permission=permitted`; use `train_local_ctc` from `train_ctc.py`.

## Not implemented / release gates

No model fine-tuning run or representative Amharic/Oromo/Tigrinya speech corpus is included. The optional trainer targets CTC-compatible Wav2Vec2/MMS architectures only; Whisper and SeamlessM4T require architecture-specific training paths and are not covered by this trainer. No accent/dialect or code-switch performance claim is made. A usable training run requires licensed/consented speech, transcript adjudication, speaker-disjoint partitions, hardware profiling and independent language review.

**Evidence boundary:** the current WER/CER fixture scores text pairs, not ASR model performance.
