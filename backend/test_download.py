#!/usr/bin/env python3
"""Test script to download DeepSeek-OCR model files"""
from transformers import AutoConfig

model_name = "deepseek-ai/DeepSeek-OCR"
print(f"Downloading config and model files for {model_name}...")

try:
    config = AutoConfig.from_pretrained(model_name, trust_remote_code=True)
    print(f"Config downloaded successfully")
except Exception as e:
    print(f"Error: {e}")
