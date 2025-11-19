from pathlib import Path

# 当前文件在: <PROJECT_ROOT>/src/med_qa/config.py
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# 目录配置
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
MODELS_DIR = PROJECT_ROOT / "models"

# Kaggle 数据集名称
KAGGLE_DATASET = "jickymen/medical-large-language-model-fine-tuning"

# 默认的原始文件名（你刚刚看到的就是这两个）
DEFAULT_TRAIN_JSON = RAW_DATA_DIR / "train.json"
DEFAULT_DEV_JSON = RAW_DATA_DIR / "dev.json"

