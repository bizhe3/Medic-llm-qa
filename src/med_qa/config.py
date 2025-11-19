from pathlib import Path

# 项目根目录（假设本文件路径为 src/med_qa/config.py）
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
MODELS_DIR = PROJECT_ROOT / "models"

# Kaggle 数据集名称
KAGGLE_DATASET = "jickymen/medical-large-language-model-fine-tuning"
