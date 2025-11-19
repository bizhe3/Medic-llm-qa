# Med-LLM-QA: 医疗科普问答助手（微调 + RAG + LangChain Agent）

本项目目标：构建一个基于大模型微调 + 检索增强（RAG）+ LangChain Agent 的在线医疗科普问答 Demo，
用于展示完整的 LLM 应用工程化能力（而非提供真实医疗诊断建议）。

## 目录结构

- `src/med_qa/`：核心源码（配置、数据预处理、训练、推理、Agent 等）
- `scripts/`：工具脚本（如：下载 Kaggle 数据集）
- `data/raw/`：原始数据（不纳入 Git）
- `data/processed/`：清洗/重排后的训练数据（不纳入 Git）
- `models/`：微调后的模型权重/适配器（不纳入 Git）
- `notebooks/`：实验用 Notebook

## 开发流程（简要）

1. 本地编写代码并提交到 GitHub
2. 在 Google Colab 上克隆仓库
3. 使用 Kaggle API 下载数据集
4. 编写并运行微调脚本（QLoRA / 全参数微调）
5. 构建 RAG + LangChain Agent，完成在线问答 Demo
