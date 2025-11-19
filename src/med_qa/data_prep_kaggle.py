"""
数据预处理脚本：把 Kaggle 医疗微调数据集转换成统一的指令格式。

在项目根目录下运行：
    python -m med_qa.data_prep_kaggle
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

from .config import (
    RAW_DATA_DIR,
    PROCESSED_DATA_DIR,
    DEFAULT_TRAIN_JSON,
    DEFAULT_DEV_JSON,
)


# 常见的字段名字候选
INSTRUCTION_KEYS = [
    "instruction",
    "query",
    "question",
    "ask",
    "input",
    "prompt",
    "user",
    "title",
]

OUTPUT_KEYS = [
    "output",
    "answer",
    "response",
    "target",
    "label",
    "reply",
]


def load_json_any(path: Path) -> Any:
    """兼容 list/dict 结构地加载 JSON。"""
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    # 如果顶层是 dict 且其中有 list，就尽量取那个 list
    if isinstance(data, dict):
        for v in data.values():
            if isinstance(v, list):
                return v
    return data


def guess_simple_qa_keys(sample: Dict[str, Any]) -> Tuple[str | None, str | None]:
    """尝试从单轮 QA 样本中猜测提问和回答的字段名。"""
    instr_key = next((k for k in INSTRUCTION_KEYS if k in sample), None)
    out_key = next((k for k in OUTPUT_KEYS if k in sample), None)
    return instr_key, out_key


def normalize_conversation_sample(sample: Dict[str, Any]) -> List[Dict[str, str]]:
    """
    处理多轮对话格式的样本。
    支持字段：
        - conversations: [{"from": "user"/"assistant", "value": "..."}]
        - messages: [{"role": "user"/"assistant", "content": "..."}]
    返回：一个样本可能拆成多个 (instruction, input, output) 三元组。
    """
    conv = sample.get("conversations") or sample.get("messages")
    if not isinstance(conv, list):
        return []

    # 标准化 role/text
    norm_msgs = []
    for m in conv:
        role = (
            m.get("role")
            or m.get("from")
            or m.get("speaker")
            or m.get("author")
            or ""
        )
        text = (
            m.get("content")
            or m.get("value")
            or m.get("text")
            or m.get("utterance")
            or ""
        )
        role = str(role).lower().strip()
        text = str(text).strip()
        if not role or not text:
            continue

        if role.startswith("user") or role in {"patient", "human"}:
            role_std = "user"
        elif role.startswith("assistant") or role in {"doctor", "gpt", "ai"}:
            role_std = "assistant"
        else:
            role_std = role

        norm_msgs.append({"role": role_std, "text": text})

    examples: List[Dict[str, str]] = []
    history: List[Dict[str, str]] = []
    pending_user: str | None = None

    for m in norm_msgs:
        if m["role"] == "user":
            pending_user = m["text"]
        elif m["role"] == "assistant" and pending_user is not None:
            # 将之前所有对话作为 history
            history_text = ""
            if history:
                history_text = "\n".join(
                    f"{h['role']}: {h['text']}" for h in history
                )

            examples.append(
                {
                    "instruction": pending_user,
                    "input": history_text,
                    "output": m["text"],
                }
            )

            # 更新 history
            history.append({"role": "user", "text": pending_user})
            history.append({"role": "assistant", "text": m["text"]})
            pending_user = None

    return examples


def normalize_single_sample(sample: Dict[str, Any]) -> List[Dict[str, str]]:
    """
    通用入口：
    - 优先尝试多轮对话格式（conversations/messages）
    - 否则尝试单轮 QA 格式（question/answer, instruction/output 等）
    """
    # 1) 多轮对话
    conv_examples = normalize_conversation_sample(sample)
    if conv_examples:
        return conv_examples

    # 2) 单轮 QA
    instr_key, out_key = guess_simple_qa_keys(sample)
    if instr_key and out_key:
        instr = str(sample[instr_key]).strip()
        out = str(sample[out_key]).strip()
        if instr and out:
            return [
                {
                    "instruction": instr,
                    "input": "",
                    "output": out,
                }
            ]

    # 3) 兜底：找不到就丢弃
    return []


def process_split(path: Path, split_name: str) -> List[Dict[str, Any]]:
    """处理 train/dev 的某一个文件，返回统一格式的样本列表。"""
    if not path.exists():
        raise FileNotFoundError(f"{split_name} file not found: {path}")

    raw = load_json_any(path)
    if not isinstance(raw, list):
        raise ValueError(f"Unexpected JSON structure in {path}, expected a list.")

    processed: List[Dict[str, Any]] = []

    for idx, sample in enumerate(raw):
        if not isinstance(sample, dict):
            continue
        norm_list = normalize_single_sample(sample)

        for ex in norm_list:
            ex = {
                "instruction": ex["instruction"],
                "input": ex.get("input", ""),
                "output": ex["output"],
                "source": "kaggle_med",
                "orig_split": split_name,
            }
            processed.append(ex)

    print(
        f"[{split_name}] 原始样本数: {len(raw)}, "
        f"转换后样本数（展开多轮对话）: {len(processed)}"
    )
    return processed


def write_jsonl(path: Path, data: List[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for item in data:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    print(f"已写入 {len(data)} 条样本 -> {path}")


def main():
    print("RAW_DATA_DIR:", RAW_DATA_DIR)
    print("PROCESSED_DATA_DIR:", PROCESSED_DATA_DIR)

    train_data = process_split(DEFAULT_TRAIN_JSON, "train")
    dev_data = process_split(DEFAULT_DEV_JSON, "dev")

    # 直接使用原始的 train/dev 划分
    out_train = PROCESSED_DATA_DIR / "kaggle_med_train.jsonl"
    out_dev = PROCESSED_DATA_DIR / "kaggle_med_dev.jsonl"

    write_jsonl(out_train, train_data)
    write_jsonl(out_dev, dev_data)

    # 打印几个样例看看
    print("\n示例样本（train 前 3 条）：")
    for ex in train_data[:3]:
        print(json.dumps(ex, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
