"""
Simple LoRA training scaffold using Hugging Face Transformers + PEFT.

This script is a minimal, opinionated example to run LoRA fine-tuning on a causal LM.
It is intended as a starting point — adjust model, tokenizer, target modules, and hyperparams to your environment.
"""
import argparse
import os
from datasets import load_dataset
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    DataCollatorForLanguageModeling,
    Trainer,
)
from peft import LoraConfig, get_peft_model


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--model', default='meta-llama/Llama-2-7b-chat', help='Base model')
    p.add_argument('--train-file', default='../data/train.jsonl', help='JSONL training file')
    p.add_argument('--output-dir', default='../out/lora', help='Output dir')
    p.add_argument('--epochs', type=int, default=3)
    p.add_argument('--batch-size', type=int, default=1)
    return p.parse_args()


def main():
    args = parse_args()

    # Load dataset
    dataset = load_dataset('json', data_files={'train': args.train_file})

    # Simple prompt-response format: join instruction + response for causal next-token training
    def build_example(ex):
        prompt = ex.get('instruction', '')
        response = ex.get('response', '')
        text = f"### Instruction:\n{prompt}\n\n### Response:\n{response}\n"
        return {'text': text}

    dataset = dataset['train'].map(build_example)

    # Tokenizer and model
    tokenizer = AutoTokenizer.from_pretrained(args.model, use_fast=True)
    # Ensure tokenizer has pad token
    if tokenizer.pad_token is None:
        tokenizer.add_special_tokens({'pad_token': '[PAD]'})

    def tokenize_fn(examples):
        return tokenizer(examples['text'], truncation=True, max_length=1024)

    tokenized = dataset.map(tokenize_fn, batched=True, remove_columns=dataset.column_names)

    model = AutoModelForCausalLM.from_pretrained(args.model, device_map='auto', load_in_8bit=False)

    # Configure LoRA
    lora_config = LoraConfig(
        r=8,
        lora_alpha=32,
        target_modules=['q_proj', 'v_proj'],
        lora_dropout=0.05,
        bias='none'
    )
    model = get_peft_model(model, lora_config)

    data_collator = DataCollatorForLanguageModeling(tokenizer, mlm=False)

    training_args = TrainingArguments(
        output_dir=args.output_dir,
        per_device_train_batch_size=args.batch_size,
        num_train_epochs=args.epochs,
        save_strategy='epoch',
        logging_steps=10,
        fp16=True,
        push_to_hub=False,
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized,
        data_collator=data_collator,
    )

    trainer.train()
    model.save_pretrained(args.output_dir)


if __name__ == '__main__':
    main()
