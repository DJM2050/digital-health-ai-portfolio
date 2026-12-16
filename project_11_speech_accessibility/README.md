# Project 11 — Low-Resource Speech Accessibility Lab

**Status:** Implemented benchmark harness; repository CI passed (run 49809140722). **Data mode:** synthetic fixtures only.

## Purpose
Establish a reproducible evaluation scaffold for speech accessibility in English, Amharic and Afaan Oromoo. It complements Project 44's multilingual text retrieval, Project 10's content approval lifecycle and Project 08's offline distribution. This project measures ASR transcript error and TTS service metadata; it does not claim to ship speech models.

## Implemented
- Unicode NFC normalization and case-folding that preserve Ethiopic and Latin-script content.
- Word error rate (WER) and character error rate (CER) using transparent edit-distance calculations.
- Per-language ASR score aggregation; no cross-language pooling is required for reviewers to inspect disparities.
- TTS service success rate, latency and optional human intelligibility score summaries.
- Reproducible JSON benchmark report with case-level results and interpretation limits.
- Tests for Unicode handling, metric calculations, language grouping, invalid inputs and report generation.

## Run
```bash
pip install -r requirements.txt
python -m project_11_speech_accessibility.benchmark
python -m pytest -q project_11_speech_accessibility/tests
```

Output: `project_11_speech_accessibility/output/benchmark.json`.

## Benchmark semantics
- ASR WER = word-level Levenshtein edits divided by reference word count; CER = character-level edits divided by reference character count after whitespace removal.
- The baseline normalizer applies Unicode NFC, case-folding and punctuation/symbol removal. It does not implement language-specific tokenization, morpheme segmentation, diacritic policy or transliteration.
- TTS latency and success are fixture metadata. The optional 1–5 human intelligibility score is not a Mean Opinion Score (MOS); formal MOS requires a defined listener panel, calibrated protocol, controlled playback and statistical reporting.
- Empty-reference edge cases use a denominator floor of one; report interpretation should inspect the reference and hypothesis counts rather than treating that convention as a standard benchmark policy.

## What is not implemented
No audio corpus, waveform ingestion, ASR inference, TTS synthesis, streaming, voice activity detection, noise robustness, speaker diarization, model training, offline speech model, hardware latency measurement or native-speaker evaluation is included. The included transcript pairs and TTS rows are synthetic fixtures. The benchmark cannot establish comparative vendor performance or real-world accessibility.

## Required next validation
1. Obtain permitted, consented speech datasets and document speaker, dialect, age and recording-condition coverage.
2. Have qualified native speakers review transcription references, orthography, normalization and task prompts for each language.
3. Evaluate at least two independently configured ASR/TTS systems under identical audio and device conditions.
4. Report confidence intervals, subgroup results, noise/codec conditions, latency percentiles, failure modes and human-rated intelligibility using a documented protocol.
5. Complete privacy, consent, retention, bias and safeguarding review before any real health-related audio collection.

Audio can contain personal and sensitive information. Do not place real patient recordings or identifying speech in this repository.