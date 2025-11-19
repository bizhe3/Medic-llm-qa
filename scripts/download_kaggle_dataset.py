"""
scripts/download_kaggle_dataset.py

在本地或 Colab 中执行：
    python scripts/download_kaggle_dataset.py

前提：
- 已经在 ~/.kaggle/kaggle.json 或环境变量中配置好 Kaggle API
"""

from pathlib import Path
from kaggle.api.kaggle_api_extended import KaggleApi

from med_qa.config import RAW_DATA_DIR, KAGGLE_DATASET


def main():
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    api = KaggleApi()
    api.authenticate()

    print(f"Downloading Kaggle dataset: {KAGGLE_DATASET}")
    api.dataset_download_files(
        dataset=KAGGLE_DATASET,
        path=str(RAW_DATA_DIR),
        unzip=True,  # 自动解压
    )

    print(f"Download finished. Files are in: {RAW_DATA_DIR}")


if __name__ == "__main__":
    main()
