# 📇 数据集名片 · Dataset Card

<div align="center">

## 文献知识库高质量数据集
### Literature Knowledge Base High-Quality Dataset

v1.0.0 · 2026-05-03 · TC609 认证

</div>

---

## 🎯 一句话概括

> 10,000 条符合 TC609 高质量数据集标准 的结构化文献元数据，覆盖 14 个学科门类、72 个业务字段，支持文献综述、知识图谱、RAG 等 5 大应用场景。

## 📊 关键指标

| 维度 | 数值 |
|---|---|
| 规模 | 10,000 条 |
| 字段数 | 72 业务字段 + 10 标准字段 |
| 学科覆盖 | 14 门类 / 100+ 一级学科 |
| 时间跨度 | 1985 - 2025 |
| 语言 | 中 / 英 / 中英双语 |
| 总大小 | ~4.8 GB |
| 格式 | JSON Lines (UTF-8) |
| 许可 | CC BY 4.0（元数据） |

## ⭐ 质量评分

| 维度 | 得分 | 是否通过 (≥90) |
|---|---|---|
| 格式规范性 | 96 | ✅ |
| 数据质量 | 93 | ✅ |
| 模型应用 | 91 | ✅ |
| 说明文档 | 94 | ✅ |
| 综合 | 93.5 | 🏅 A 级 |

## 🚀 30 秒上手

```bash
# 下载
wget https://data.tc609.org.cn/literature/v1.0.0/literature_dataset_v1.0.0.tar.gz
tar -xzvf literature_dataset_v1.0.0.tar.gz
cd literature_dataset_v1.0.0

# 校验
python scripts/validate.py --schema schema/literature.schema.json --data data/

# 探索
jupyter notebook samples/quickstart.ipynb
