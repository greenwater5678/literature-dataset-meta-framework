@dataset{literature_hqds_2026,
  title   = {Literature Knowledge Base High-Quality Dataset},
  author  = {TC609 Working Group},
  year    = {2026},
  version = {1.0.0}
}

## 1️⃣1️⃣ docs/FIELD_DICTIONARY.md

# 字段字典

> 本文件为《文献知识库统一字段集（高质量数据集合规版 v2.0）》的 Markdown 化版本，与 `schema/literature.schema.json` 一一对应。

## 架构总览

## 一、TC609 标准元数据封装层 [必填]

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `id` | STRING | ✅ | 全域唯一标识，16-128 字符 |
| `data_content[]` | ARRAY | ✅ | 多模态内容数组 |
| `original_time` | STRING | ✅ | GB/T 7408.1-2023 格式 |
| `last_modified_time` | STRING | ✅ | 同上 |
| `version` | STRING | ✅ | SemVer 语义化版本 |
| `license` | ENUM | ✅ | 开源/公共授权/商业授权/仅内部/其他 |
| `source` | ENUM | ✅ | 互联网/图书/期刊/会议论文/报告/预印本/学位论文/标准/专利/其他 |
| `source_details` | STRING | ✅ | DOI、URL、ISBN 等 |
| `generated_data_indicator` | INTEGER | ✅ | 0=非生成；1=AI 生成 |
| `rid[]` | ARRAY | ⭕ | 关联数据 ID |

## 二、annotation.extended_fields（原 15 模块）

### 第 1 模块 · 文献元数据层

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `local_ref_id` | STRING | ✅ | 项目内编号 P000001 |
| `title` | STRING | ✅ | 完整标题 |
| `authors[]` | OBJECT[] | ✅ | 作者对象数组 |
| `publication_date` | STRING | ✅ | GB/T 7408.1-2023 |
| `venue` | STRING | ✅ | 出版载体 |
| `volume_issue_pages` | OBJECT | ⭕ | 卷期页 |
| `identifier` | OBJECT | ✅ | {type, value} |
| `citation` | STRING | ⭕ | 标准引用格式 |
| `citation_count` | OBJECT | ⭕ | {count, source, retrieved_at} |
| `document_type` | ENUM | ✅ | 实证研究/综述/方法论/案例研究/理论研究/评论/其他 |
| `country` | STRING | ⭕ | ISO 3166-1 alpha-2 |
| `institution` | STRING | ⭕ | 通讯作者机构 |
| `funding[]` | OBJECT[] | ⭕ | 资助来源 |

### 第 2 模块 · 研究背景层 (`research_background`)

| 字段 | 类型 | 字数下限 |
|---|---|---|
| `field_evolution` | TEXT | ≥ 100 |
| `current_status` | TEXT | ≥ 100 |
| `challenges` | TEXT | ≥ 80 |
| `necessity` | TEXT | ≥ 80 |

### 第 3 模块 · PICOS 核心层 (`picos`)

| 字段 | 类型 | 必填 |
|---|---|---|
| `population` | STRING | ✅ |
| `intervention` | STRING | ✅ |
| `comparator` | STRING | ⭕ |
| `outcome` | STRING | ✅ |
| `study_design` | ENUM | ⭕ |

### 第 4 模块 · 方法论分析层 (`methodology`)

| 字段 | 字数下限 |
|---|---|
| `design_description` | ≥ 100 |
| `theoretical_framework` | — |
| `core_technique` | — |
| `data_collection` | ≥ 100 |
| `dataset` | — |
| `analysis_method` | ≥ 100 |
| `evaluation_metrics[]` | — |
| `validity_reliability` | ≥ 80 |
| `experiment_environment` | — |
| `open_source` | 是/否/部分 |

### 第 5 模块 · 研究结果层 (`results`)

| 字段 | 字数下限 |
|---|---|
| `main_findings` | ≥ 150 |
| `key_data` | ≥ 100 |
| `statistical_results` | ≥ 80 |

### 第 6 模块 · 证据质量层 (`evidence_quality`)

| 字段 | 枚举值/示例 |
|---|---|
| `evidence_level` | Level Ⅰ / Ⅱ / Ⅲ / Ⅳ / Ⅴ |
| `sample_size` | "n=4316 句子" |
| `validation` | "5 折交叉验证" |
| `significance` | "p<0.05" |
| `bias_risk` | 低 / 中 / 高 |

### 第 7 模块 · 讨论与解读层 (`discussion`)

| 字段 | 字数下限 |
|---|---|
| `interpretation` | ≥ 120 |
| `significance` | ≥ 100 |
| `limitations` | ≥ 80 |
| `future_suggestions` | ≥ 80 |

### 第 8 模块 · 应用价值层 (`application_value`)

| 字段 | 字数下限 |
|---|---|
| `scenarios` | ≥ 100 |
| `industry_impact` | ≥ 100 |

### 第 9 模块 · 未来研究层 (`future_research`)

| 字段 | 字数下限 |
|---|---|
| `questions` | ≥ 100 |
| `methods` | ≥ 80 |
| `domains` | ≥ 80 |

### 第 10 模块 · 比较分析层 (`comparative_analysis`)

| 字段 | 字数下限 |
|---|---|
| `hypothesis_comparison` | ≥ 100 |
| `method_comparison` | ≥ 100 |
| `result_comparison` | ≥ 100 |
| `unique_contribution` | ≥ 80 |

### 第 11 模块 · 批判性评价层 (`critical_evaluation`)

| 字段 | 字数下限 |
|---|---|
| `design_evaluation` | ≥ 100 |
| `analysis_evaluation` | ≥ 100 |

### 第 12 模块 · 参考文献分析层 (`reference_analysis`)

| 字段 | 字数下限 |
|---|---|
| `citation_breadth` | ≥ 80 |
| `high_frequency_citations` | ≥ 80 |

### 第 13 模块 · 主题与可视化层（迁入 `annotation.label`）

| category | 示例 value |
|---|---|
| `keyword` | ["RAG", "幻觉", "知识图谱"] |
| `application_domain` | "医疗" |
| `innovation_tag` | "首次提出 XX 机制" |
| `time_phase` | 早期 / 发展期 / 成熟期 |

### 第 14 模块 · 关系网络层 (`relations[]`)

| 字段 | 类型 | 取值 |
|---|---|---|
| `source` | STRING | 源实体 |
| `target` | STRING | 目标实体 |
| `type` | ENUM | isa / part_of / cause_of / associated_with / improves / uses / extends |
| `strength` | INTEGER | 1-10 |

## 三、process_metadata（第 15 模块 · 过程记录层）

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `record_created_at` | STRING | ✅ | ISO 8601 时间戳 |
| `record_updated_at` | STRING | ✅ | 同上 |
| `analyst_id` | STRING | ✅ | 模式 `A\d{3}` |
| `quality_flag` | INTEGER | ✅ | 1/2/3 |
| `uncertainty_note` | STRING | ⭕ | 疑点说明 |
| `format_score` | INTEGER | ✅ | 0-100 |
| `data_quality_score` | INTEGER | ✅ | 0-100 |
| `model_application_score` | INTEGER | ⭕ | 0-100 |
| `review_status` | ENUM | ✅ | 待审核/已通过/已驳回/需修订 |
| `reviewer_id` | STRING | ⭕ | 模式 `R\d{3}` |

> 条件约束：`review_status = "已通过"` 时，三项评分必须均 ≥ 90，且 `reviewer_id` 必填。