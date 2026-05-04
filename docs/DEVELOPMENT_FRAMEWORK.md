# 文献知识库数据集 — 开发框架规范

> **文档定位**：本文件定义数据集项目的元框架架构、领域扩展机制、需求发现流程及技术实现规范。面向开发者和架构师，用于指导核心层维护、领域配置开发、工具链扩展等工作。
>
> **版本**：v1.2.6
> **更新日期**：2026-05-04
> **维护方式**：本文档为活文档，新需求通过 PR 提交变更，经评审后更新。

---

## 目录

1. [架构总览](#1-架构总览)
2. [核心通用层](#2-核心通用层)
3. [领域配置规格 DCS](#3-领域配置规格-dcs)
4. [需求发现引擎](#4-需求发现引擎)
5. [领域配置生成](#5-领域配置生成)
6. [动态 Schema 组合](#6-动态-schema-组合)
7. [验证与校验体系](#7-验证与校验体系)
8. [文件目录规范](#8-文件目录规范)
   - 8.1 [推荐目录结构](#81-推荐目录结构)
   - 8.2 [新增领域的工作流程](#82-新增领域的工作流程)
   - 8.3 [文件生命周期管理与版本控制策略](#83-文件生命周期管理与版本控制策略)
9. [用户交互流程](#9-用户交互流程)
10. [Prompt 模块化设计](#10-prompt-模块化设计)
11. [扩展指南](#11-扩展指南)
12. [版本历史](#12-版本历史)

## 附录

- [附录 A：分析框架类型参考](#附录-a分析框架类型参考)
- [附录 B：DCS 生成质量检查清单](#附录-bdcs-生成质量检查清单)
- [附录 C：记录格式示例](#附录-c记录格式示例)

---

## 1. 架构总览

### 1.1 设计哲学

本项目采用**"元框架 + 领域配置生成引擎"**的架构：

- **核心层（Core）**：绝对通用、无领域偏向，面向所有学科共用。
- **领域层（Domain）**：非预设，由大模型在用户选择研究方向后动态生成，经用户确认后激活。
- **运行时（Runtime）**：核心 Schema + 领域配置 动态组合生成最终校验规则和数据结构。

### 1.2 架构分层

```
┌─────────────────────────────────────────────────────────────┐
│  用户交互层（UI / CLI / API）                                 │
│  - 需求发现对话 / 领域推荐 / DCS 编辑 / 数据录入               │
├─────────────────────────────────────────────────────────────┤
│  领域配置生成层                                              │
│  - IntentAnalyzer（需求分析）                                │
│  - DomainConfigGenerator（DCS 生成）                         │
│  - SchemaComposer（运行时 Schema 组合）                       │
├─────────────────────────────────────────────────────────────┤
│  核心框架层                                                  │
│  - core.schema.json（通用字段定义）                           │
│  - 核心受控词表（学科编码 / 文献类型 / 关系类型）               │
│  - 基础工具链（validate / stats / migrate）                  │
├─────────────────────────────────────────────────────────────┤
│  数据持久层                                                  │
│  - JSON Lines 数据文件                                       │
│  - 领域配置文件（DCS）                                        │
│  - 运行时 Schema 缓存                                         │
│  - 质量追溯日志                                               │
└─────────────────────────────────────────────────────────────┘
```

### 1.3 关键术语

| 术语 | 英文 | 含义 |
|---|---|---|
| 元框架 | Meta-Framework | 不预设任何领域内容的底层架构 |
| DCS | Domain Configuration Spec | 领域配置规格，定义某领域的字段、词表、规则 |
| 运行时 Schema | Runtime Schema | core.schema.json + DCS 动态合并后的最终校验规则 |
| 需求发现 | Intent Discovery | 通过自然语言交互引导用户明确研究领域的过程 |
| 结构化摘要 | Structured Abstract | 替代固定 PICOS 的可配置分析框架槽位 |

---

## 2. 核心通用层

### 2.1 设计原则

核心层必须**彻底去领域化**。以下内容**禁止**出现在 core.schema.json 中：

- 医学专用字段（如 PICOS、evidence_level、bias_risk）
- 学科特定的分析框架假设
- 领域专属枚举值

### 2.2 核心 Schema 结构

核心 Schema 包含以下顶层字段：

| 层级 | 字段/模块 | 说明 |
|---|---|---|
| TC609 封装层 | `id`, `data_content[]`, `original_time`, `last_modified_time`, `version`, `license`, `source`, `source_details`, `generated_data_indicator`, `rid[]` | 符合 TC609-5-2025 标准，所有记录必填 |
| 内容层 | `data_content[].media_type` | 支持 `text`/`image`/`audio`/`video`/`table`/`code`/`formula`，其中 `formula` 为扩展新增 |
| 标注层 | `annotation.label[]` | 通用标签：`discipline`, `discipline_sub`, `keyword`, `document_type` |
| 扩展字段层 | `annotation.extended_fields` | 通用文献元数据 + 两个动态槽位（见下） |
| 过程层 | `process_metadata` | 记录创建/更新、分析师、质量评分、审核状态 |

### 2.3 动态槽位设计

`extended_fields` 内预留两个**领域可注入**的容器：

```json
{
  "abstract_structured": {
    "type": "object",
    "description": "结构化摘要槽位，领域配置决定具体子字段",
    "additionalProperties": true
  },
  "domain_specific": {
    "type": "object",
    "description": "领域专属字段容器，由 DCS 动态注入 Schema",
    "additionalProperties": true
  }
}
```

- `abstract_structured`：替代固定的 PICOS，承载不同学科的结构化分析框架（如 Technical Contribution、SoK、Conceptual Framework）。
- `domain_specific`：承载完全自定义的领域字段（如隐私保护的 `privacy_model`、临床医学的 `clinical_trial_registration`）。

### 2.4 核心受控词表

核心层维护 3 份通用受控词表（位于 `schema/controlled_vocab/`）：

| 词表 | 内容 | 说明 |
|---|---|---|
| `discipline_codes.json` | 学科门类与一级学科编码 | 引用《研究生教育学科专业目录（2022年）》 |
| `document_types.json` | 文献类型 | 实证研究 / 综述 / 方法论 / 案例研究 / 理论研究 / 评论 / 其他 |
| `relation_types.json` | 实体关系类型 | isa / cause_of / associated_with / improves / part_of / uses / extends |

**注意**：`evidence_levels.json`（证据等级）因带有强烈医学偏向，从核心层移除，下放为医学领域配置的专属词表。

---

## 3. 领域配置规格 DCS

### 3.1 文件规范

DCS 是 JSON 文件，命名规则：

```
domain_configs/{domain_id}.v{version}.json

示例：
domain_configs/privacy_protection.v1.0.0.json
domain_configs/clinical_medicine.v1.0.0.json
```

### 3.2 DCS 顶层结构

```json
{
  "domain_id": "隐私保护领域唯一标识（snake_case）",
  "domain_name": "领域显示名称",
  "discipline_codes": ["关联的学科代码列表"],
  "version": "语义化版本",
  "generated_by": "llm / manual / hybrid",
  "abstract_template": { "结构化摘要模板定义" },
  "domain_fields": [ "领域专属字段定义列表" ],
  "controlled_vocabs": [ "领域受控词表列表" ],
  "validation_hooks": [ "语义校验规则列表" ],
  "annotation_guidelines": "标注指南（Markdown）",
  "discovery_trace": { "需求发现过程追溯（可选）" }
}
```

### 3.3 abstract_template（结构化摘要模板）

定义该领域文献摘要应拆分的章节。示例（隐私保护 / Technical Contribution）：

```json
{
  "template_name": "Technical_Contribution",
  "sections": [
    {
      "key": "problem_definition",
      "label": "问题定义",
      "type": "text",
      "required": true,
      "min_length": 80,
      "description": "论文解决的核心问题",
      "placeholder": "例如：如何在联邦学习场景下防御成员推断攻击"
    },
    {
      "key": "threat_model",
      "label": "威胁模型",
      "type": "text",
      "required": true,
      "min_length": 50,
      "description": "攻击者假设与能力",
      "placeholder": "例如：半诚实聚合服务器，可观察所有客户端梯度"
    },
    {
      "key": "proposed_solution",
      "label": "方案概述",
      "type": "text",
      "required": true,
      "min_length": 100,
      "description": "核心方法与技术路线"
    },
    {
      "key": "baseline_comparison",
      "label": "对比基线",
      "type": "array",
      "required": false,
      "description": "用于对比的已有方法"
    },
    {
      "key": "theoretical_guarantee",
      "label": "理论保证",
      "type": "text",
      "required": false,
      "min_length": 50,
      "description": "形式化证明或理论边界"
    }
  ]
}
```

**type 取值**：`text` / `enum` / `number` / `array` / `boolean` / `object`

### 3.4 domain_fields（领域专属字段）

定义注入 `domain_specific` 容器的字段。示例：

```json
{
  "key": "privacy_model",
  "type": "object",
  "label": "隐私模型",
  "description": "论文采用的隐私保护形式化模型",
  "required": false,
  "properties": {
    "model_type": {
      "type": "enum",
      "label": "模型类型",
      "enum_values": ["差分隐私", "k-匿名", "联邦学习", "同态加密", "安全多方计算", "可信执行环境", "零知识证明", "其他"]
    },
    "model_subtype": {
      "type": "string",
      "label": "子类型"
    },
    "privacy_budget": {
      "type": "string",
      "label": "隐私预算",
      "validation_rules": [
        {
          "rule_type": "pattern",
          "value": "^[εe]=[\\d.]+(,\\s*[δd]=10\\^\\{-\\d+\\})?$",
          "error_message": "隐私预算格式应为 ε=0.1 或 ε=1.0, δ=10^{-6}"
        }
      ]
    }
  }
}
```

**字段属性说明**：

| 属性 | 必填 | 说明 |
|---|---|---|
| `key` | 是 | 字段键名，英文 snake_case |
| `type` | 是 | `string`/`number`/`integer`/`boolean`/`array`/`object` |
| `label` | 是 | 中文显示名 |
| `description` | 否 | 字段用途说明 |
| `required` | 否 | 该字段在领域内是否必填，默认 false |
| `properties` | 条件 | type=object/array 时定义子结构 |
| `validation_rules` | 否 | 校验规则列表 |
| `controlled_vocab_ref` | 否 | 关联的受控词表 ID |

**validation_rules 支持的 rule_type**：

- `min_length` / `max_length`：字符串长度限制
- `pattern`：正则表达式匹配（Python re 兼容）
- `range`：数值范围 `{"min": 0, "max": 100}`
- `enum`：枚举值列表
- `custom`：自定义校验（需配合 validation_hooks）

### 3.5 controlled_vocabs（领域受控词表）

```json
{
  "vocab_id": "privacy_model_types",
  "name": "隐私模型类型",
  "description": "隐私保护论文中使用的形式化隐私模型",
  "entries": [
    {
      "code": "DP",
      "name": "差分隐私",
      "description": "Differential Privacy",
      "synonyms": ["Differential Privacy", "DP"]
    },
    {
      "code": "DP_Central",
      "name": "中心化差分隐私",
      "parent_code": "DP",
      "synonyms": ["Central DP", "CDP"]
    }
  ]
}
```

### 3.6 validation_hooks（语义校验规则）

用于表达字段间的逻辑依赖关系：

```json
{
  "name": "隐私模型字段必填检查",
  "condition": "keywords contain ['差分隐私', '联邦学习', 'Differential Privacy']",
  "check": "domain_specific.privacy_model.model_type is not null",
  "severity": "warning"
}
```

**severity 级别**：
- `error`：校验不通过，记录被拒绝
- `warning`：记录可被接受，但标记待修正
- `info`：仅提示，不影响记录状态

### 3.7 默认领域配置

项目提供一个默认激活的综合文献精读分析配置，覆盖旧版文献知识库统一字段集中的全部 72 字段（15 模块）。

**文件位置**：`domain_configs/comprehensive_literature_analysis.v1.0.0.json`

**设计意图**：
- 保留已验证的深度文献分析框架，避免已有字段规范浪费
- 作为"全学科默认"配置，用户不选择特定领域时自动加载
- 核心层仍保持最小化，72 字段通过 `domain_specific` 容器注入，不破坏元框架通用性

**字段映射概览**：

| 模块 | 字段数 | 核心层对应 | 说明 |
|---|---|---|---|
| 第一模块：元数据层（补充） | 5 | `domain_specific.module_01_metadata` | 补充 `citation_format`、`citation_count`、`funding_source`、`volume_issue_pages` |
| 第二模块：研究背景层 | 4 | `domain_specific.module_02_background` | 领域发展历程、研究现状、现存问题、研究必要性 |
| 第三模块：PICOS 核心层 | 5 | `domain_specific.module_03_picos` | 医学/实证研究专用，非医学论文可留空 |
| 第四模块：方法论分析层 | 10 | `domain_specific.module_04_methodology` | 设计描述、理论框架、核心技术、数据收集、数据集、分析方法、评估指标、效度信度、实验环境、是否开源 |
| 第五模块：研究结果层 | 3 | `domain_specific.module_05_results` | 主要发现、关键数据、统计结果 |
| 第六模块：证据质量层 | 5 | `domain_specific.module_06_evidence` | 证据等级、样本量、验证方式、统计显著性、偏倚风险 |
| 第七模块：讨论与解读层 | 4 | `domain_specific.module_07_discussion` | 结果解释、研究意义、局限性、后续建议 |
| 第八模块：应用价值层 | 2 | `domain_specific.module_08_application` | 应用场景、行业影响 |
| 第九模块：未来研究层 | 3 | `domain_specific.module_09_future` | 未来问题、方法、领域 |
| 第十模块：比较分析层 | 4 | `domain_specific.module_10_comparison` | 假设/方法/结果对比、独特贡献 |
| 第十一模块：批判性评价层 | 2 | `domain_specific.module_11_critical` | 设计评价、数据分析评价 |
| 第十二模块：参考文献分析层 | 2 | `domain_specific.module_12_references` | 引用广度、高频引用 |
| 第十三模块：主题与可视化层 | 3 | `domain_specific.module_13_themes` | 应用领域、创新点标签、时间阶段 |
| 第十四模块：关系网络层 | 1（数组） | `domain_specific.module_14_relations` | 概念实体关系列表 |
| 第十五模块：过程记录补充 | 1 | `domain_specific.module_15_notes` | 不确定性备注 |

**使用方式**：
- **默认加载**：系统初始化时自动激活本 DCS，用户无需感知领域选择即可获得完整的 72 字段分析框架
- **快速模式切换**：用户可选择不加载本 DCS，仅使用核心通用层（4 类标签 + 基础元数据），适合快速录入
- **叠加模式**：在默认 DCS 基础上，可额外叠加具体领域配置（如 `privacy_protection` 或 `clinical_medicine`），实现"通用深度分析 + 领域专属字段"的组合

**受控词表**：本 DCS 自带 6 份领域词表——`study_design_types`、`open_source_status`、`evidence_levels`、`bias_risk_levels`、`time_phases`、`relation_types`。

**样本文件**：`samples/by_domain/comprehensive_literature_analysis_10.jsonl` 提供一条完整填充的示例记录。

---

## 4. 需求发现引擎

### 4.1 设计目标

解决用户"说不清楚自己研究领域"的问题。通过自然语言交互，大模型承担**需求分析师**角色，引导用户从模糊描述走向清晰定位。

### 4.2 交互流程

```
用户输入自然语言描述
        ↓
IntentAnalyzer 分析意图
        ↓
├─ 置信度 ≥ 0.8 → 展示推断结果，请求确认
│
└─ 置信度 < 0.8 → 进入多轮澄清（1-3轮）
        ↓
仍不足 → 展示候选方案 A/B/C 供选择
        ↓
用户确认领域定位
        ↓
结果作为上下文传入 DomainConfigGenerator
```

### 4.3 分析输出格式

IntentAnalyzer 输出结构：

```json
{
  "intent_analysis": {
    "core_concepts": ["核心概念列表"],
    "tech_keywords": ["技术关键词列表"],
    "application_scenario": "应用场景描述"
  },
  "domain_inference": {
    "primary_discipline": {"code": "08", "sub_code": "0812", "name": "计算机科学与技术"},
    "secondary_disciplines": [...],
    "confidence": 0.91,
    "reasoning": "推断理由"
  },
  "sub_field": "细分子方向",
  "recommended_framework": {
    "type": "Technical_Contribution",
    "reasoning": "推荐理由"
  },
  "predicted_key_fields": [
    {"name": "privacy_model", "type": "object", "purpose": "用途说明"}
  ],
  "clarification_questions": ["追问1", "追问2"]
}
```

### 4.4 多轮澄清机制

当置信度不足时，系统向用户提问。问题类型包括：

1. **研究重心选择题**：算法设计类 / 系统应用类 / 理论分析类 / 综述调研类
2. **技术深度选择题**：您更关注 X 还是 Y？
3. **数据类型确认**：结构化数据 / 非结构化数据 / 两者皆有

每轮回答后更新置信度，最多 3 轮。仍不足时展示 2-3 个候选方案供用户直接选择。

### 4.5 与 DCS 生成的衔接

需求发现的结果通过 `confirmed_intent` 对象传递给 DCS 生成模块，作为 Prompt 上下文：

- 主学科和相关学科 → 指导 DCS 的 `discipline_codes`
- 子方向和关键词 → 指导 `abstract_template` 和 `domain_fields` 的内容
- 推荐分析框架 → 直接决定 `abstract_template.template_name`
- 预测的关键字段 → 作为 DCS 生成的必含字段清单

---

## 5. 领域配置生成

### 5.1 生成输入

DomainConfigGenerator 接收以下信息：

- 用户原始输入（自然语言描述）
- 确认后的需求分析结果（`confirmed_intent`）
- 用户对澄清问题的回答
- 用户的手动调整（如有）

### 5.2 生成输出

完整的 DCS JSON 文件，包含：
- `abstract_template`
- `domain_fields`
- `controlled_vocabs`
- `validation_hooks`
- `annotation_guidelines`

### 5.3 用户编辑界面

DCS 生成后，系统以表单化界面展示，用户可：

- 增删 `abstract_template.sections` 中的章节
- 增删 `domain_fields` 中的字段
- 修改 `controlled_vocabs` 中的条目
- 调整 `validation_hooks` 中的规则
- 修改 `annotation_guidelines`

编辑完成后点击"确认并激活"，系统保存 DCS 文件并触发 SchemaComposer。

---

## 6. 动态 Schema 组合

### 6.1 组合器职责

`SchemaComposer` 负责将核心 Schema 与 DCS 合并为**运行时 Schema**。

### 6.2 组合规则

1. **基础层**：深拷贝 `core.schema.json`
2. **结构化摘要注入**：将 DCS 的 `abstract_template.sections` 转换为 JSON Schema 的 `properties`，注入到 `extended_fields.abstract_structured`
3. **领域字段注入**：将 DCS 的 `domain_fields` 转换为 JSON Schema，注入到 `extended_fields.domain_specific`
4. **受控词表映射**：将 DCS 中的 `enum_values` 和 `controlled_vocab_ref` 转换为 JSON Schema 的 `enum` 约束

### 6.3 运行时 Schema 缓存

生成的运行时 Schema 保存到：

```
schema/runtime/{domain_id}.runtime.schema.json
```

该目录不入版本控制（`.gitignore`），由 CI/CD 或用户激活时自动生成。

### 6.4 组合时机

- 用户首次激活领域配置时
- 用户编辑 DCS 后重新激活时
- DCS 版本升级时（major/minor/patch 按语义化版本规则触发）

---

## 7. 验证与校验体系

### 7.1 三层校验架构

| 层级 | 校验器 | 职责 | 依据 |
|---|---|---|---|
| L1 格式校验 | JSON Schema Validator | 数据类型、必填性、格式、枚举值 | 运行时 Schema |
| L2 词表校验 | ControlledVocabValidator | 字段值是否属于对应受控词表 | DCS 的 controlled_vocabs |
| L3 语义校验 | DomainValidator | 字段间逻辑一致性、条件必填 | DCS 的 validation_hooks |

### 7.2 验证脚本接口

```bash
# 通用模式（无领域校验，仅 core schema）
python scripts/validate.py --schema schema/core.schema.json --data data/

# 领域模式（自动组合 + 三层校验）
python scripts/validate.py --domain privacy_protection --data data/

# 组合并保存运行时 Schema（不执行数据校验）
python scripts/schema_composer.py --domain privacy_protection --output schema/runtime/
```

### 7.3 校验日志

输出格式为 CSV，字段：

```csv
record_id,local_ref_id,file,line,validation_time,schema_pass,error_count,issues
```

`issues` 列最多记录前 5 条错误信息，以 ` | ` 分隔。

---

## 8. 文件目录规范

### 8.1 推荐目录结构

```
项目根目录/
├── schema/
│   ├── core.schema.json                    # 核心通用 Schema（去领域化）
│   ├── core.schema.json.md                 # 核心 Schema 字段说明
│   ├── domain-config.schema.json           # DCS 本身的 JSON Schema 校验文件
│   ├── controlled_vocab/                   # 核心受控词表（所有学科共用）
│   │   ├── discipline_codes.json
│   │   ├── document_types.json
│   │   └── relation_types.json
│   └── runtime/                            # 运行时生成的 Schema（自动创建，不入版本控制）
│       └── .gitkeep
│
├── domain_configs/                         # 领域配置文件（用户/领域级）
│   ├── privacy_protection.v1.0.0.json
│   ├── clinical_medicine.v1.0.0.json
│   └── _template/                          # 大模型生成模板与参考示例
│       ├── intent_analysis_prompt.md       # IntentAnalyzer 的 Prompt 模板
│       ├── dcs_generation_prompt.md        # DomainConfigGenerator 的 Prompt 模板
│       └── privacy_protection_example.json # DCS 参考示例
│
├── domain_vocab/                           # 从 DCS 提取的领域受控词表（便于独立引用）
│   ├── privacy_protection/
│   │   ├── privacy_model_types.json
│   │   ├── attack_types.json
│   │   └── regulation_codes.json
│   └── ...
│
├── data/                                   # 数据文件（JSON Lines）
│   └── literature_part-00001.jsonl
│
├── scripts/
│   ├── validate.py                         # 增强版校验脚本（支持 --domain）
│   ├── schema_composer.py                  # Schema 动态组合器
│   ├── domain_config_generator.py          # 调用大模型生成 DCS 的入口脚本
│   ├── intent_analyzer.py                  # 需求发现引擎入口脚本
│   ├── stats.py                            # 统计脚本（需适配动态字段）
│   └── migrate_from_v0.py
│
├── docs/
│   ├── universal/                          # 通用文档（所有用户共用）
│   │   ├── README.md
│   │   ├── CORE_FIELD_DICTIONARY.md        # 核心字段字典（通用 72 字段说明）
│   │   ├── BUILD_PROCESS.md
│   │   ├── USAGE_GUIDE.md
│   │   └── DEVELOPMENT_FRAMEWORK.md        # 本文档
│   └── domain_guides/                      # 领域指南（从 DCS 渲染生成）
│       └── privacy_protection/
│           ├── ANNOTATION_GUIDE.md
│           └── FIELD_REFERENCE.md
│
├── samples/
│   ├── universal_10.jsonl                  # 通用跨学科样本
│   └── by_domain/
│       ├── privacy_protection_10.jsonl
│       └── ...
│
├── quality/
│   ├── validation_log.csv                  # 最新校验日志
│   ├── audit_trail.jsonl                   # 审核流水
│   └── quality_report.json                 # 质量报告
│
├── CHANGELOG.md
├── DATASET_CARD.md
└── MANIFEST.json
```

### 8.2 新增领域的工作流程

开发者或用户新增一个领域时，按以下步骤操作：

1. 在 `domain_configs/` 下创建 `{domain_id}.v1.0.0.json`
2. 在 `domain_vocab/{domain_id}/` 下放置提取后的词表文件（可由脚本自动从 DCS 提取）
3. 运行 `python scripts/schema_composer.py --domain {domain_id}` 生成运行时 Schema
4. 运行 `python scripts/validate.py --domain {domain_id} --data data/` 测试校验
5. 在 `samples/by_domain/` 下提供至少 5 条领域样本
6. 在 `docs/domain_guides/{domain_id}/` 下提供标注指南（可从 DCS 的 `annotation_guidelines` 自动生成）

### 8.3 文件生命周期管理与版本控制策略

#### 8.3.1 设计原则

按"更新频率分离"原则管理项目文件，避免高频变更污染稳定基线，也避免冻结文件被误修改。分为四类：

| 分类 | 图标 | 更新周期 | 类比 |
|---|---|---|---|
| 基本冻结 | 🔒 | 发布后不动，仅主版本升级时变更 | 宪法 |
| 低频更新 | 🐢 | 半年 ~ 数年 | 法律修正案 |
| 中频更新 | 🚶 | 每次数据集发版或领域配置迭代 | 年报 |
| 高频更新 | 🔄 | 每次数据变化或每日构建 | 流水 |

#### 8.3.2 核心层文件更新频率

核心层文件（`schema/` 与通用脚本）的去领域化设计直接影响了各自的更新频率：

| 文件/目录 | 分类 | 更新触发条件 | 版本号联动 | 说明 |
|---|---|---|---|---|
| `schema/core.schema.json` | 🐢 | 通用字段增删、TC609 标准修订 | ✅ MAJOR/MINOR | 去领域化后的通用层 |
| `schema/domain-config.schema.json` | 🐢 | DCS 规格定义升级 | ✅ MINOR | DCS 本身的 JSON Schema |
| `schema/controlled_vocab/discipline_codes.json` | 🐢 | 教育部学科目录更新 | ✅ MINOR | 3-5 年一次 |
| `schema/controlled_vocab/document_types.json` | 🔒 | 枚举扩展（极罕见） | ✅ MINOR | 所有学科共用 |
| `schema/controlled_vocab/relation_types.json` | 🐢 | 核心本体扩展 | ✅ MINOR | 影响下游知识图谱 |
| `scripts/validate.py` 核心逻辑 | 🐢 | 校验引擎 Bug 修复 | ❌ | 领域规则通过 DCS 动态加载，不硬编码 |
| `scripts/schema_composer.py` | 🐢 | 组合逻辑变更 | ❌ | 运行时 Schema 自动生成 |
| `scripts/intent_analyzer.py` | 🚶 | Prompt 优化 | ❌ | 需求分析模板迭代 |
| `scripts/domain_config_generator.py` | 🚶 | Prompt 优化 | ❌ | DCS 生成模板迭代 |
| `scripts/stats.py` | 🔄 | 新增统计维度 | ⭕ | 按需迭代 |

> **关键变更说明**：`evidence_levels.json` 因带有强烈医学偏向，已从核心层 `schema/controlled_vocab/` 移除，下放为医学领域配置的专属词表（位于 `domain_vocab/clinical_medicine/`）。

#### 8.3.3 领域层文件更新频率

领域层文件的生命周期与具体领域绑定：

| 文件/目录 | 分类 | 更新触发条件 | 版本号联动 |
|---|---|---|---|
| `domain_configs/{domain_id}.v*.json` | 🚶 | 领域配置迭代（字段/词表/规则调整） | ✅ PATCH/MINOR |
| `domain_vocab/{domain_id}/*.json` | 🚶 | 随 DCS 更新而提取生成 | ✅ PATCH |
| `docs/domain_guides/{domain_id}/` | 🚶 | 随 DCS 更新而渲染生成 | ✅ PATCH |
| `samples/by_domain/{domain_id}_*.jsonl` | 🚶 | 对应领域数据刷新 | ⭕ |
| `schema/runtime/*.runtime.schema.json` | 🔄 | 激活/更新领域配置时自动生成 | ❌ |

**自动生成产物管理**：
- `schema/runtime/` 下的运行时 Schema **不入版本控制**，由 CI/CD 或用户激活时自动生成
- `docs/domain_guides/` 下的领域指南可从 DCS 的 `annotation_guidelines` 渲染生成，可选择性入版本控制
- `domain_vocab/` 下的词表文件建议入版本控制，便于下游独立引用

#### 8.3.4 数据层与质量文件更新频率

| 文件 | 分类 | 更新触发条件 | 自动化程度 |
|---|---|---|---|
| `data/literature_part-*.jsonl` | 🔄 | 每批次新增 | ✅ 全自动（标注流水线） |
| `quality/validation_log.csv` | 🔄 | 每次跑校验 | ✅ 全自动 |
| `quality/audit_trail.jsonl` | 🔄 | 每次审核动作 | ✅ 全自动追加 |
| `quality/quality_report_v*.json` | 🚶 | 版本发布（文件名带版本，发布后本身冻结） | ✅ 评测流水线 |
| `MANIFEST.json` | 🔄 | release 时汇总重算 | ✅ CI 强制生成 |
| `samples/sample_10.jsonl` | 🔄 | 数据分布变化 | ⭕ 自动抽样 |
| `CHANGELOG.md` | 🚶 | 每次发版追加 | ⭕ Patch 级可脚本生成，Major/Minor 需人工撰写叙事 |
| `DATASET_CARD.md` | 🚶 | 版本发布 | ✅ 模板 + 变量替换 |
| `docs/README.md` | 🚶 | 规模数字、质量评分、版本号 | ✅ 模板 + 变量替换 |
| `docs/CONTENT_PROFILE.md` | 🚶 | 学科分布、关键词统计 | ✅ stats.py 自动生成 |
| `LICENSE` | 🔒 | 法律协议变更 | ❌ |

#### 8.3.5 Git 分支策略

```text
main              ← 核心框架 + 稳定领域配置（🔒 + 🐢 类文件基线）
├── release/*     ← 数据集版本发布（🚶 类文件在此定稿）
├── data/*        ← 数据追加（🔄 类数据滚动更新）
└── domain/*      ← 领域配置迭代（如 domain/privacy_protection/v1.0.1）
```

**分支使用规范**：
- `main`：仅合并经过评审的核心层变更和稳定的领域配置
- `release/v{version}`：发版分支，冻结后打 tag，MANIFEST.json 在此分支最终生成
- `data/YYYYMMDD`：数据批次追加，不修改 Schema 或领域配置
- `domain/{domain_id}/v{version}`：单个领域配置的迭代开发，完成后合并至 main

#### 8.3.6 .gitignore 配置建议

```gitignore
# 🔄 高频自动生成产物，不入版本控制
schema/runtime/
quality/validation_log.csv
quality/audit_trail.jsonl

# 🔄 大体积数据文件（通过对象存储分发）
data/*.jsonl

# 自动生成领域文档（可选：如需锁定可入版本控制）
docs/domain_guides/*/FIELD_REFERENCE.md
docs/domain_guides/*/ANNOTATION_GUIDE.md

# 开发环境
__pycache__/
*.pyc
.env
```

#### 8.3.7 pre-commit 钩子配置建议

```yaml
# .pre-commit-config.yaml（建议新增）
repos:
  - repo: local
    hooks:
      - id: schema-dict-sync
        name: "Check Schema ↔ Field Dictionary sync"
        entry: scripts/check_schema_dict_sync.py
        files: ^(schema/.*|docs/universal/CORE_FIELD_DICTIONARY\.md)$
      
      - id: dcs-schema-valid
        name: "Validate DCS against domain-config.schema.json"
        entry: scripts/validate_dcs.py
        files: ^domain_configs/.*\.json$
      
      - id: runtime-schema-freshness
        name: "Warn if runtime schema is stale"
        entry: scripts/check_runtime_schema_freshness.py
        files: ^(domain_configs/.*|schema/core\.schema\.json|schema/domain-config\.schema\.json)$
      
      - id: vocab-version-check
        name: "Check controlled vocab changes bump version"
        entry: scripts/check_vocab_version_bump.py
        files: ^schema/controlled_vocab/.*\.json$
```

**坑点防范对照表**：

| 坑点 | 后果 | 防范措施 |
|---|---|---|
| 改了 Schema 忘了改 `CORE_FIELD_DICTIONARY.md` | 文档与实际不符，校验失败 | pre-commit 钩子 `schema-dict-sync` |
| 改了 DCS 忘了重新生成运行时 Schema | 校验脚本使用旧规则 | pre-commit 钩子 `runtime-schema-freshness` |
| 数据更新后忘了重算 `MANIFEST.json` | 下载者无法验证完整性 | CI release 流水线强制生成 |
| CHANGELOG 与 `version` 字段不一致 | 用户无法追溯变更 | 发布脚本统一读取 `MANIFEST.json` 中的版本 |
| 受控词表扩展未升版本号 | 下游系统"沉默失效" | pre-commit 钩子 `vocab-version-check` |
| `validation_log.csv` 被提交到 Git | 仓库膨胀 | `.gitignore` 排除 + 改发对象存储 |

#### 8.3.8 Git 仓库初始化与基线锁定记录

> **执行时间**：2026-05-04  
> **分支**：`master`  
> **初始提交**：`c4f7818`  
> **提交信息**：`Initial commit: baseline v1.2.0 - meta-framework core, de-domainized schema, domain vocab migration, samples updated`

本节记录项目 Git 仓库的实际初始化过程，供未来维护者参考。当需要回滚到正确基线或重建仓库时，可直接按此记录操作。

**初始化步骤**

```powershell
# 1. 初始化仓库
git init

# 2. 添加 .gitignore（内容见 8.3.6 节）
# 3. 暂存所有文件
git add -A

# 4. 首次提交（使用临时作者信息，后续推送前请替换为自己的信息）
git -c user.name="Your Name" -c user.email="your@email.com" commit -m "Initial commit: baseline v1.2.0"
```

**已纳入版本控制的文件（43 个）**

| 类别 | 代表文件 |
|---|---|
| 核心文档 | `docs/DEVELOPMENT_FRAMEWORK.md`、`CHANGELOG.md`、`README.md` 等 |
| Schema 文件 | `schema/literature.schema.json`、`schema/tc609_envelope.schema.json` 等 |
| 通用受控词表 | `schema/controlled_vocab/discipline_codes.json`、`document_types.json`、`relation_types.json` |
| 领域词表 | `domain_vocab/clinical_medicine/evidence_levels.json` |
| 样本数据 | `samples/sample_10.jsonl`、`samples/by_domain/privacy_protection_10.jsonl` |
| 工具脚本 | `scripts/validate.py`、`scripts/stats.py`、`scripts/migrate_from_v0.py` |
| 项目元数据 | `MANIFEST.json`、`LICENSE`、`DATASET_CARD.md` |
| 原始文档 | 根目录下 `.docx` 文件及其 `.txt` 提取版本 |

**已被正确排除的文件**

| 文件/目录 | 排除原因 |
|---|---|
| `data/*.jsonl` | 大体积数据文件，通过对象存储分发 |
| `quality/validation_log.csv` | 高频自动生成的校验流水 |
| `quality/audit_trail.jsonl` | 高频自动生成的审核流水 |
| `schema/runtime/` | 运行时自动生成的组合 Schema |

**回滚到正确基线的方法**

若后续更新出错，可立即回到本基线：

```powershell
# 强制回滚到初始提交（会丢失当前未提交的修改，请谨慎）
git reset --hard c4f7818

# 若已推送到远程，需强制推送（仅限个人仓库）
git push --force origin master
```

**后续注意事项**

1. **作者信息配置**：当前提交使用了临时作者名。在正式推送至 GitHub 前，请在本地仓库配置真实信息：
   ```powershell
   git config user.name "你的姓名"
   git config user.email "你的邮箱"
   ```

2. **临时提取文件**：提交中包含了之前用 `python-docx` 从 Word 文档提取的 `.txt` 文件。若未来不需要这些临时产物，可在 `.gitignore` 中增加规则并执行 `git rm --cached *.txt` 将其移出版本控制。

3. **远程仓库关联**：如需推送到 GitHub，执行：
   ```powershell
   git remote add origin https://github.com/{username}/{repo}.git
   git push -u origin master
   ```

---

## 9. 用户交互流程

### 9.1 首次使用完整流程

```
[用户打开系统]
    ↓
[展示通用框架，提示可录入基础字段]
    ↓
[顶部引导："告诉我您的研究方向，解锁专业字段"]
    ↓
[用户输入自然语言描述]
    ↓
[IntentAnalyzer 分析意图，输出领域推断]
    ↓
    ├─ 置信度 ≥ 0.8 → 展示推断结果
    │
    └─ 置信度 < 0.8 → 多轮澄清提问
            ↓
        仍不足 → 展示候选方案 A/B/C
            ↓
[用户确认/调整/选择领域定位]
    ↓
[DomainConfigGenerator 基于确认结果生成 DCS 草案]
    ↓
[表单化展示 DCS，用户可编辑字段/词表/规则]
    ↓
[用户点击"确认并激活"]
    ↓
[SchemaComposer 组合生成运行时 Schema]
    ↓
[系统自动生成领域指南文档和样本模板]
    ↓
[用户进入领域增强的数据录入模式]
    ↓
[录入数据时，校验脚本执行三层校验]
```

### 9.2 领域配置迭代流程

```
[用户进入"我的领域配置"管理页面]
    ↓
[选择编辑现有配置]
    ↓
[修改字段/词表/规则]
    ↓
[系统自动升级版本号（patch 级）]
    ↓
[SchemaComposer 重新生成运行时 Schema]
    ↓
[提示用户：旧数据是否需要迁移检查]
    ↓
[用户确认后，新配置生效]
```

---

## 10. Prompt 模块化设计

### 10.1 拆分原则

将大模型调用拆分为两个独立模块，降低耦合和成本：

| 模块 | 职责 | 建议模型 | 调用频次 |
|---|---|---|---|
| **IntentAnalyzer** | 分析用户自然语言，输出领域推断和澄清问题 | 轻量模型（如 GPT-3.5 / Claude 3 Haiku） | 1-3 轮对话 |
| **DomainConfigGenerator** | 基于确认结果生成完整 DCS | 强模型（如 GPT-4o / Claude 3.5 Sonnet） | 1 次 |

### 10.2 IntentAnalyzer Prompt 输入

```markdown
## 用户输入
"{user_input}"

## 对话历史（如有）
{conversation_history}

## 可用学科代码（节选）
{discipline_codes_excerpt}

## 任务
1. 提炼核心概念和技术关键词
2. 推断主学科和相关学科（含置信度）
3. 推荐分析框架类型
4. 预测关键字段
5. 若置信度<0.8，生成 1-3 个澄清问题

## 输出格式
严格 JSON，符合以下 Schema：
{output_json_schema}
```

### 10.3 DomainConfigGenerator Prompt 输入

```markdown
## 用户原始描述
"{user_input}"

## 确认后的需求分析结果
{confirmed_intent_json}

## 澄清问答（如有）
{clarification_qa}

## 用户手动调整（如有）
{user_adjustments}

## 任务
基于以上信息，生成完整的 Domain Configuration Spec。

## 约束
- 字段命名英文 snake_case，label 用中文
- 所有枚举值必须穷举最常见情况
- validation_rules 中的 pattern 使用 Python re 兼容语法
- annotation_guidelines 面向标注员，需包含常见陷阱提示

## 输出格式
严格 JSON，符合 DCS Schema。
```

### 10.4 Prompt 模板管理

Prompt 模板文件存放于：

```
domain_configs/_template/
├── intent_analysis_prompt.md
├── dcs_generation_prompt.md
└── {domain_id}_example.json       # 各领域参考示例（用于 few-shot）
```

更新 Prompt 时：
1. 修改模板文件
2. 在测试环境验证生成质量
3. 记录变更原因到本文档版本历史
4. 提交 PR 合并

### 10.5 文献结构化提取 Prompt

用于指导大语言模型从学术论文中提取 72 字段结构化信息。

**Prompt 文件位置**：`prompts/paper_extraction_v1.md`

**设计原则**：
- **分阶段提取**：P1（元数据）→ P2（深度分析），降低单次调用复杂度
- **字段置信度分层**：高置信度字段由 LLM 直接提取，低置信度字段（如批判性评价、关系网络）建议人工复核
- **不确定性记录**：所有推测性内容必须在 `module_15_notes.uncertainty_notes` 中声明

**提取策略**：

| 阶段 | 字段范围 | 调用时机 | 建议模型 |
|---|---|---|---|
| **P1 元数据** | TC609 外层 + `annotation` + 第一模块 | 论文首次录入 | 中强模型 |
| **P2 深度分析** | 第二~十五模块 | P1 确认无误后 | 强模型 |

**字段分工建议**：

| 置信度 | 代表字段 | 处理方式 |
|---|---|---|
| 高 | 标题、作者、DOI、年份、关键词、module_04_methodology | LLM 自动提取，人工抽检 5% |
| 中 | module_05_results、module_07_discussion | LLM 提取后人工核对数值 |
| 低 | module_02_background、module_11_critical、module_14_relations | 建议人工主导，LLM 辅助草稿 |

**批量处理工作流**：

```
论文1 文本 → LLM(P1) → 人工确认元数据 → LLM(P2) → 人工复核深度字段 → 追加到 literature_part-*.jsonl
论文2 文本 → ...
...
累计 10~20 篇 → 集中人工抽检（重点 module_02/07/11/14）→ 修正批次错误
```

**单篇论文录入流程（草稿→校验→入库）**：

为避免格式错误直接进入正式数据文件，每篇论文采用**两段式录入**：

```
LLM 提取 → 保存到 samples/sample_10.jsonl（草稿区）
    ↓
JSON 语法校验（llm_json_validator.py）
    ├─ 失败 → 复制修复 Prompt 回传 LLM → 修正后重新保存到草稿区
    ↓
Schema 语义校验（validate.py）
    ├─ 失败 → 人工修正对应字段 → 重新校验
    ↓
正式入库 → 追加到 data/literature_part-00001.jsonl
    ↓
清空草稿区（可选）→ 准备下一篇
```

**详细操作步骤**：

| 步骤 | 命令/操作 | 说明 |
|---|---|---|
| 1. 准备 Prompt | 在 `prompts/paper_extraction_v1.md` 的【用户补充信息】区域填写 `citation_count`（可选）和 `citation_format` | `local_ref_id` 无需填写，由入库脚本自动分配 |
| 2. LLM 提取 | 发送论文全文 + 补充信息给 LLM，获取单行 JSON | LLM 输出时 `local_ref_id` 可填 `P000000` 占位 |
| 3. 草稿保存 | 将 LLM 输出的单行 JSON 覆盖写入 `samples/sample_10.jsonl` | 每篇论文独占一行 |
| 4. 语法校验 | `python scripts/llm_json_validator.py --input samples/sample_10.jsonl --line 1` | 检查括号匹配、逗号、换行符等 JSON 语法问题 |
| 5. 生成修复 Prompt（如失败） | 追加 `--prompt` 参数 | 自动输出生成好的 Prompt，复制后回传给 LLM 即可 |
| 6. 一键入库（推荐） | `python scripts/llm_json_validator.py --input samples/sample_10.jsonl --line 1 --commit` | 校验通过 + 无重复 → 自动分配 `local_ref_id` → 追加到正式文件 → 清空草稿 |
| 7. 语义校验（可选） | `python scripts/validate.py --domain comprehensive_literature_analysis data/literature_part-00001.jsonl` | 检查字段类型、枚举值、必填项等是否符合 Schema |

> **💡 `--commit` 参数内置安全机制**：
> 1. **JSON 语法校验失败** → 跳过入库，提示修复
> 2. **标题重复检测** → 若该论文已存在于 `literature_part-00001.jsonl`，提示"该数据已经存在，无需重复提交"，跳过入库
> 3. **自动分配 `local_ref_id`** → 扫描正式文件获取当前最大序号，自动分配下一个（如 `P000001`、`P000002`），同时替换 JSON 中两个位置的 `local_ref_id`
> 4. **入库路径自动解析** → 通过相对路径定位 `../data/literature_part-00001.jsonl`，与草稿文件位置解耦

**质量校验**：

提取完成后，使用项目脚本验证：

```powershell
# 1. JSON 语法校验（快速定位括号、逗号、换行符等格式错误）
python scripts/llm_json_validator.py --input samples/sample_10.jsonl --line 1

# 2. Schema 语义校验（字段类型、枚举值、必填项等）
python scripts/validate.py --domain comprehensive_literature_analysis samples/sample_10.jsonl
```

---

## 11. 扩展指南

### 11.1 新增核心字段

若所有领域都需要的新字段：

1. 修改 `schema/core.schema.json`
2. 更新 `docs/universal/CORE_FIELD_DICTIONARY.md`
3. 更新 `scripts/validate.py` 中的通用校验逻辑
4. 在 `CHANGELOG.md` 中记录（按语义化版本升级 minor 版本）
5. 提供 `migrate_from_v{n}.py` 迁移脚本

### 11.2 新增分析框架类型

若某领域需要一种新的 `abstract_template.template_name`：

1. 在 DCS 的 `abstract_template` 中直接定义（无需修改核心层）
2. 如该框架具有跨领域通用性，可将其加入 `_template/` 作为推荐模板
3. 在本文档中补充该框架的说明

### 11.3 新增校验规则类型

若 DCS 的 `validation_rules` 需要新的 `rule_type`：

1. 修改 `schema/domain-config.schema.json`，扩展 `rule_type` 枚举
2. 在 `scripts/validate.py` 的 `DomainValidator` 中实现对应校验逻辑
3. 更新本文档 3.4 节的规则类型表格

### 11.4 领域配置共享与复用

DCS 文件可跨项目复用。推荐方式：

- 将成熟领域的 DCS 提交到项目仓库的 `domain_configs/` 目录
- 其他用户通过 `domain_id` 直接引用
- 复用时可根据自身需求 fork 并修改版本号

---

## 12. 版本历史

| 版本 | 日期 | 变更内容 | 作者 |
|---|---|---|---|
| v1.2.6 | 2026-05-04 | `scripts/llm_json_validator.py` 增强 `--commit` 参数：新增标题重复检测（入库前自动比对正式数据文件，若论文已存在则提示跳过）；新增 `local_ref_id` 自动分配机制（扫描正式文件获取最大序号，自动分配并替换 JSON 中两个位置的 `local_ref_id`）；更新第 10.5 节"详细操作步骤"：新增"准备 Prompt"和"LLM 提取"步骤，明确 `local_ref_id` 无需用户填写；`prompts/paper_extraction_v1.md` 优化规则 13 和"用户补充信息"区域，移除 `local_ref_id` 手动填写项；文档版本号更新为 v1.2.6 | — |
| v1.2.5 | 2026-05-04 | `prompts/paper_extraction_v1.md` 新增规则 13"基础元数据字段强制提取"：明确 DOI、`local_ref_id`、`citation_format`、`citation_count`、`volume_issue_pages`、`funding_source` 的提取来源、格式要求和缺失处理规范；更新 `module_01_metadata` 示例为更具体的填充值；文档版本号更新为 v1.2.5 | — |
| v1.2.4 | 2026-05-04 | 新增 `scripts/llm_json_validator.py`：LLM 输出 JSON 语法校验与修复辅助脚本，支持错误定位、上下文显示、修复 Prompt 自动生成、批量校验；新增 `--commit` 参数实现校验通过后自动追加到 `data/literature_part-00001.jsonl` 并清空草稿；更新第 10.5 节"单篇论文录入流程"，完善草稿→校验→入库两段式工作流；`prompts/paper_extraction_v1.md` 新增规则 7-12（统计显著性、统计结果、通讯作者、JSON 嵌套结构完整性、逗号与换行检查、输出前自我验证）；文档版本号更新为 v1.2.4 | — |
| v1.2.3 | 2026-05-04 | 新增 `prompts/paper_extraction_v1.md`：完整的 72 字段文献结构化提取 Prompt；新增第 10.5 节"文献结构化提取 Prompt"，包含分阶段提取策略（P1/P2）、字段置信度分层、批量处理工作流、质量校验命令；文档版本号更新为 v1.2.3 | — |
| v1.2.2 | 2026-05-04 | 新增第 3.7 节"默认领域配置"：将旧版 72 字段文献知识库统一字段集封装为 `comprehensive_literature_analysis.v1.0.0.json` DCS，作为全学科默认激活配置；创建对应样本 `samples/by_domain/comprehensive_literature_analysis_10.jsonl`；文档版本号更新为 v1.2.2 | — |
| v1.2.1 | 2026-05-04 | 新增第 8.3.8 节"Git 仓库初始化与基线锁定记录"：记录实际执行的 Git init、.gitignore 创建、首次提交（commit `c4f7818`）全过程，包含已纳入/排除的文件清单、回滚指令、作者信息配置提醒；文档版本号更新为 v1.2.1 | — |
| v1.2.0 | 2026-05-04 | 新增附录 C"记录格式示例"：提供通用模式与领域增强模式（隐私保护）的完整 JSON 样例、新旧格式对比说明、样本文件存放规范；更新 `samples/sample_10.jsonl` 为通用格式（去领域化，移除 PICOS / evidence_quality 等医学专用字段）；新建 `samples/by_domain/privacy_protection_10.jsonl` 作为领域增强样本 | — |
| v1.1.0 | 2026-05-04 | 新增第 8.3 节"文件生命周期管理与版本控制策略"：包含 Schema 拆分后的更新频率重映射（核心层/领域层/数据层）、`evidence_levels.json` 移除核心层的说明、validate.py 核心与领域规则拆分、自动生成产物管理策略、Git 分支增加 `domain/*`、.gitignore 与 pre-commit 钩子配置建议、坑点防范对照表 | — |
| v1.0.0 | 2026-05-04 | 初始版本：定义元框架架构、DCS 规格、需求发现引擎、动态 Schema 组合、三层校验体系、文件目录规范、Prompt 模块化设计 | — |

---

## 附录 A：分析框架类型参考

| 框架类型 | 适用领域 | 典型章节 | 说明 |
|---|---|---|---|
| PICOS | 医学、循证研究 | Population / Intervention / Comparator / Outcome / Study Design | 传统医学文献分析框架 |
| Technical_Contribution | 计算机科学、工程技术 | Problem Definition / Threat Model / Proposed Solution / Baseline Comparison / Theoretical Guarantee | 技术创新类论文 |
| SoK | 安全、隐私、系统 | Systematization Scope / Categorization / Comparison Dimensions / Open Problems | 系统化综述 |
| Conceptual_Framework | 社会科学、管理学 | Core Concepts / Propositions / Boundary Conditions / Implications | 理论构建类 |
| Case_Analysis | 法学、公共政策、商业 | Case Background / Key Issues / Analysis / Recommendations | 案例分析类 |
| Experimental_Study | 心理学、教育学、实验科学 | Hypothesis / Design / Variables / Procedure / Results / Limitations | 实验研究类 |
| Custom | 任何领域 | 用户自定义章节 | 完全灵活配置 |

---

## 附录 B：DCS 生成质量检查清单

新领域配置生成后，按以下清单自查：

- [ ] `domain_id` 符合 snake_case 规范
- [ ] `discipline_codes` 均为有效学科代码
- [ ] `abstract_template.sections` 至少包含 3 个章节
- [ ] `domain_fields` 中的 `key` 不互相重复
- [ ] `validation_rules` 中的 `pattern` 可在 Python 中正则匹配
- [ ] `controlled_vocabs` 中的 `vocab_id` 全局唯一
- [ ] `annotation_guidelines` 字数不少于 500 字，包含常见陷阱
- [ ] 使用 `scripts/schema_composer.py` 能成功生成运行时 Schema
- [ ] 使用 `scripts/validate.py --domain {id}` 能通过样本数据校验
- [ ] `samples/by_domain/{id}_10.jsonl` 至少包含 5 条符合 DCS 的样本

---

## 附录 C：记录格式示例

> **说明**：本附录提供数据记录的 JSON 格式示例，展示通用模式（无领域激活）与领域增强模式（以隐私保护领域为例）的结构差异。

### C.1 通用模式记录（未激活领域配置）

通用模式下，`abstract_structured` 和 `domain_specific` 均为空对象 `{}`，仅使用核心通用字段。适用于用户尚未选择研究领域，或论文本身不需要领域专属字段的场景。

```json
{
  "id": "d6c9a4d5e57597df8fe30f09ae44c985",
  "data_content": [
    {
      "media_type": "text",
      "content_role": "title",
      "content": "Retrieval-Augmented Generation for Hallucination Mitigation in Large Language Models",
      "encoding": "utf-8"
    },
    {
      "media_type": "text",
      "content_role": "abstract",
      "content": "本文提出基于检索增强生成（RAG）的幻觉缓解机制...",
      "encoding": "utf-8"
    }
  ],
  "original_time": "2024-03-15T00:00:00+08:00",
  "last_modified_time": "2026-05-04T10:00:00+08:00",
  "version": "1.0.0",
  "license": "开源",
  "source": "会议论文",
  "source_details": "10.1145/3703155",
  "generated_data_indicator": 0,
  "rid": [],
  "annotation": {
    "label": [
      {"category": "discipline", "value": "08 工学"},
      {"category": "discipline_sub", "value": "0812 计算机科学与技术"},
      {"category": "keyword", "value": ["RAG", "幻觉缓解", "知识图谱", "大语言模型"]},
      {"category": "document_type", "value": "实证研究"}
    ],
    "annotation_method": "人机协同",
    "annotator": "领域专家",
    "extended_fields": {
      "local_ref_id": "P000001",
      "title": "Retrieval-Augmented Generation for Hallucination Mitigation in Large Language Models",
      "authors": [
        {"name": "张三", "is_first": true, "is_corresponding": false, "affiliation": "清华大学计算机系"}
      ],
      "publication_date": "2024-03-15",
      "venue": "NeurIPS 2024",
      "identifier": {"type": "DOI", "value": "10.1145/3703155"},
      "document_type": "实证研究",
      "country": "CN",
      "institution": "清华大学",
      "abstract_structured": {},
      "domain_specific": {}
    }
  },
  "process_metadata": {
    "record_created_at": "2024-06-01T10:30:00+08:00",
    "record_updated_at": "2026-05-04T10:00:00+08:00",
    "analyst_id": "A001",
    "quality_flag": 1,
    "format_score": 95,
    "data_quality_score": 92,
    "model_application_score": 91,
    "review_status": "已通过",
    "reviewer_id": "R001"
  }
}
```

**通用模式的关键特征**：
- `annotation.label` 仅包含 4 类通用标签：`discipline`、`discipline_sub`、`keyword`、`document_type`
- `extended_fields.abstract_structured` 为空对象 `{}`
- `extended_fields.domain_specific` 为空对象 `{}`
- 不包含任何领域专属字段（如 PICOS、evidence_level、privacy_model 等）

### C.2 领域增强模式记录（以隐私保护领域为例）

当用户激活了隐私保护领域配置（`domain_configs/privacy_protection.v1.0.0.json`）后，记录中填充了该 DCS 定义的 `abstract_template` 章节和 `domain_fields` 字段。

```json
{
  "id": "a1b2c3d4e5f678901234567890123456",
  "data_content": [
    {
      "media_type": "text",
      "content_role": "title",
      "content": "Differentially Private Federated Learning for Medical Image Analysis",
      "encoding": "utf-8"
    },
    {
      "media_type": "text",
      "content_role": "abstract",
      "content": "本文提出一种面向医疗影像分析的差分隐私联邦学习框架DP-FedMed...",
      "encoding": "utf-8"
    }
  ],
  "original_time": "2024-08-15T00:00:00+08:00",
  "last_modified_time": "2026-05-04T10:00:00+08:00",
  "version": "1.0.0",
  "license": "开源",
  "source": "期刊",
  "source_details": "10.1109/TMI.2024.3456789",
  "generated_data_indicator": 0,
  "rid": [],
  "annotation": {
    "label": [
      {"category": "discipline", "value": "08 工学"},
      {"category": "discipline_sub", "value": "0812 计算机科学与技术"},
      {"category": "keyword", "value": ["差分隐私", "联邦学习", "医疗影像", "隐私保护"]},
      {"category": "document_type", "value": "实证研究"}
    ],
    "annotation_method": "人机协同",
    "annotator": "领域专家",
    "extended_fields": {
      "local_ref_id": "P000004",
      "title": "Differentially Private Federated Learning for Medical Image Analysis",
      "authors": [
        {"name": "张三", "is_first": true, "affiliation": "清华大学计算机系"},
        {"name": "李四", "is_first": false, "is_corresponding": true, "affiliation": "北京协和医院放射科"}
      ],
      "publication_date": "2024-08-15",
      "venue": "IEEE Transactions on Medical Imaging",
      "identifier": {"type": "DOI", "value": "10.1109/TMI.2024.3456789"},
      "document_type": "实证研究",
      "country": "CN",
      "institution": "清华大学",
      "abstract_structured": {
        "problem_definition": "如何在联邦学习场景下保护医疗影像数据的患者隐私，同时维持模型训练效果",
        "threat_model": "半诚实聚合服务器与好奇的参与方，可推断训练数据中的敏感信息",
        "proposed_solution": "基于自适应梯度裁剪与噪声注入的本地差分隐私机制DP-FedMed",
        "baseline_comparison": ["FedAvg + 无保护", "McMahan et al. DP-FedAvg", "Truex et al. LDP-FL"],
        "theoretical_guarantee": "满足(ε,δ)-差分隐私，其中ε=1.0, δ=10^{-6}，效用损失上界为O(√d/nε)"
      },
      "domain_specific": {
        "privacy_model": {
          "model_type": "差分隐私",
          "model_subtype": "本地差分隐私",
          "privacy_budget": "ε=1.0, δ=10^{-6}",
          "composition": "矩会计"
        },
        "threat_model": {
          "attacker_capability": "半诚实",
          "attack_type": ["成员推断攻击", "梯度泄漏攻击"],
          "trust_assumption": "聚合服务器不可信，客户端之间互不信任"
        },
        "regulatory_framework": ["GDPR", "PIPL", "HIPAA"],
        "open_source_artifacts": {
          "code_available": true,
          "code_url": "https://github.com/example/dp-fedmed",
          "dataset_available": false,
          "evaluation_tools": ["Opacus", "Google DP Library"]
        }
      }
    }
  },
  "process_metadata": {
    "record_created_at": "2024-09-01T09:00:00+08:00",
    "record_updated_at": "2026-05-04T10:00:00+08:00",
    "analyst_id": "A004",
    "quality_flag": 1,
    "format_score": 94,
    "data_quality_score": 93,
    "model_application_score": 92,
    "review_status": "已通过",
    "reviewer_id": "R003"
  }
}
```

**领域增强模式的关键特征**：
- `abstract_structured` 填充了 DCS 定义的 `Technical_Contribution` 模板章节（problem_definition / threat_model / proposed_solution / baseline_comparison / theoretical_guarantee）
- `domain_specific` 填充了隐私保护领域的专属字段（privacy_model / threat_model / regulatory_framework / open_source_artifacts）
- 所有字段均经过对应运行时 Schema 的校验

### C.3 新旧格式对比说明

| 维度 | 旧格式（v0.x） | 新格式（v1.0+ 通用模式） | 新格式（v1.0+ 领域增强模式） |
|---|---|---|---|
| 结构化分析 | 固定 PICOS（医学专用） | `abstract_structured: {}`（空，待领域配置注入） | `abstract_structured` 按 DCS 模板填充 |
| 证据等级 | `evidence_quality`（核心层） | ❌ 已移除 | 下放为医学领域 `domain_specific` 字段 |
| 领域字段 | 无扩展机制 | `domain_specific: {}`（空） | `domain_specific` 按 DCS 字段定义填充 |
| 标签类别 | 8 类（含 evidence_level / application_domain / time_phase） | 4 类通用标签 | 4 类通用标签 + 领域可选扩展 |
| 适用场景 | 仅适合医学实证研究 | 所有学科通用基础录入 | 特定领域的深度结构化录入 |

### C.4 样本文件存放位置

| 文件路径 | 格式类型 | 说明 |
|---|---|---|
| `samples/sample_10.jsonl` | 通用模式 | 3 条跨学科样本，展示未激活领域时的最小字段集 |
| `samples/by_domain/privacy_protection_10.jsonl` | 领域增强模式 | 2 条隐私保护领域样本，展示 `abstract_structured` + `domain_specific` 的完整填充 |

**录入工作流建议**：
1. 若用户未选择领域 → 按通用模式录入，`abstract_structured` 和 `domain_specific` 留空
2. 若用户已选择领域且 DCS 已激活 → 按对应 DCS 的 `abstract_template` 和 `domain_fields` 提取并填充
3. 若领域尚未建立 → 先走"需求发现 → DCS 生成"流程（见第 4-5 章），再按生成的 DCS 录入

---

> **维护提示**：本文档采用 Markdown 格式，章节使用二级标题（##），子章节使用三级标题（###）。新增内容请按现有结构追加，修改历史请记录在"版本历史"表中。
