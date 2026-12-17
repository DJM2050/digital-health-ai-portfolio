# Project 27 — Low-Resource Language Model Adaptation Lab

**Status:** Corpus governance and optional PEFT training launcher implemented; no model training claimed.

Provides permission-gated text corpus preparation, exact-content deduplication, content-hash train/test separation, corpus manifest and explicit LoRA configuration. The optional `train_peft.py` loads only a locally available model (`local_files_only=True`) and requires the optional `peft-training` dependencies and user-supplied dataset/model. CI never downloads model weights.

Install optional extras from `requirements-peft.txt` only when the target model, tokenizer, GPU/CPU budget, licensing, data permissions and language evaluation protocol have been approved. See [MODEL_CARD.md](MODEL_CARD.md) for the current no-training status and future release gates. Run tests with `python -m pytest -q project_27_low_resource_adaptation/tests`.

No Amharic/Afaan Oromoo/Tigrinya training dataset is bundled, no training run or model-quality gain is claimed, and the generic seq2seq LoRA target modules must be adapted and verified for the chosen model architecture. Human language review and held-out native-speaker evaluation are mandatory.
