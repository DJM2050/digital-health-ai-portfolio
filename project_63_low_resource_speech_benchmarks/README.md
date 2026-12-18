# Project 63 — Low-Resource Ethiopian Speech Benchmark & Research Toolkit

**Status: slice-aware WER/CER transcript benchmark and metadata report implemented; no audio model or research result claimed.**

## Implemented

- Language, dialect and recording-condition slices.
- Corpus-level micro WER/CER and macro-averaged utterance WER/CER by language/dialect/condition using Project 53's Unicode-normalized edit-distance implementation.
- Strict case metadata and language validation; empty reference transcripts are rejected rather than assigned a misleading zero-denominator score.
- Synthetic text probe cases for Amharic, Afaan Oromoo and Tigrinya.
- Explicit flags that audio inference and research publication have not occurred.
- Tests and benchmark report.

## Run

```bash
python -m pytest -q project_63_low_resource_speech_benchmarks/tests
python -m project_63_low_resource_speech_benchmarks.benchmark
```

## Not implemented / release gates

No representative corpus, waveform-level noise augmentation, human annotation, inter-annotator agreement, published benchmark, model comparison or open-source research contribution. Metrics describe hand-authored text pairs, not speech model performance. Public datasets require licence and consent review. Benchmark cards must document language variety, recording conditions, sample sizes, speaker-disjoint split and annotation process.

**Research gate:** release scripts and dataset references only after reproducibility, licensing, privacy and attribution review.
