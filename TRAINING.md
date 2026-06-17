# Training LoRA Adapter (Local) — GreenCompute AI Orchestrator

This guide shows how to run a minimal LoRA fine-tuning workflow using the `scripts/train_lora.py` script and the dummy dataset in `data/train.jsonl`.

Prerequisites
- A machine with a GPU (RTX 3090/4090, A100, etc.). For small experiments, 1x A100 or 1x 4090 is recommended.
- Python 3.10+ and the project virtualenv active.

Install additional packages (in your venv):
```bash
source .venv/bin/activate
pip install datasets transformers accelerate peft bitsandbytes einops
```

Run the training script (example):
```bash
cd scripts
python train_lora.py --model meta-llama/Llama-2-7b-chat --train-file ../data/train.jsonl --output-dir ../out/lora --epochs 2 --batch-size 1
```

Notes
- The script is a minimal scaffold. You may need to tune `target_modules` in `LoraConfig` depending on the base model.
- Use `accelerate config` to configure multi-GPU training if needed.
- For 7B/13B models, consider using `bitsandbytes` + `load_in_8bit=True` to reduce memory.

Next steps
- Collect and export more realistic training examples from `st.session_state.execution_history` (I can add an exporter script if you want).
- Add evaluation scripts to validate parser success and reservation validity on a held-out test set.

If you want, I can:
- Add an exporter script that converts execution history to JSONL training examples.
- Create a small evaluation harness to validate model outputs against `ResourceManager`.
