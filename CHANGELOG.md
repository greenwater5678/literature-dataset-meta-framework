# Changelog
 
本项目严格遵循 [语义化版本 2.0.0](https://semver.org/lang/zh-CN/)。

## [1.2.6] - 2026-05-04

### Added
- `scripts/llm_json_validator.py` 增强 `--commit` 参数：
  - 标题重复检测：入库前自动扫描 `literature_part-00001.jsonl`，若论文标题已存在则提示"该数据已经存在，无需重复提交"并跳过入库
  - `local_ref_id` 自动分配：扫描正式文件获取当前最大序号，自动分配下一个编号（如 `P000001`），同时替换 JSON 中 `extended_fields` 和 `module_01_metadata` 两个位置的 `local_ref_id`
- `prompts/paper_extraction_v1.md` 优化：
  - 规则 13 拆分为 A/B 两类（需用户填写 vs. 可从论文提取）
  - "用户补充信息"区域移除 `local_ref_id` 填写项，仅保留 `citation_count` 和 `citation_format`

### Changed
- `DEVELOPMENT_FRAMEWORK.md` 更新第 10.5 节"详细操作步骤"：
  - 新增"准备 Prompt"和"LLM 提取"步骤，明确用户仅需填写 `citation_count` 和 `citation_format`
  - `--commit` 安全机制说明扩展为 4 点（语法校验、重复检测、自动编号、路径解析）
- 文档版本升级至 v1.2.6

---

## [1.2.5] - 2026-05-04

### Added
- `prompts/paper_extraction_v1.md` 新增规则 13"基础元数据字段强制提取"：
  - 明确 `identifier.value` (DOI)、`local_ref_id`、`citation_format`、`citation_count`、`volume_issue_pages`、`funding_source` 的提取来源、格式要求和缺失处理规范
  - 更新 `module_01_metadata` 示例为更具体的填充值（含 APA 格式引用示例、卷期页格式、基金编号格式）

### Changed
- `DEVELOPMENT_FRAMEWORK.md` 版本升级至 v1.2.5

---

## [1.2.4] - 2026-05-04

### Added
- `scripts/llm_json_validator.py`：LLM 输出 JSON 语法校验与修复辅助脚本
  - 支持精确定位错误列号、显示上下文、智能诊断（括号匹配/尾部逗号/module_14_relations 闭合）
  - 自动生成回传 LLM 的修复 Prompt
  - 新增 `--commit` 参数：校验通过后自动追加到 `data/literature_part-00001.jsonl` 并清空草稿
- `prompts/paper_extraction_v1.md` 新增提取规则 7-12：
  - 规则 7：统计显著性与统计结果的区分（`null` 填充规范、禁止元评论）
  - 规则 8：通讯作者处理（明确标注/未提及/禁止推测）
  - 规则 9：字段值类型严格匹配
  - 规则 10：JSON 嵌套结构完整性检查（6 个高危闭合点对照表）
  - 规则 11：逗号与换行检查
  - 规则 12：输出前自我验证（括号配对计数器）

### Changed
- `DEVELOPMENT_FRAMEWORK.md` 更新第 10.5 节"单篇论文录入流程"：
  - 新增"草稿→校验→入库"两段式工作流流程图
  - 操作步骤表格简化，推荐 `--commit` 一键入库
  - 质量校验拆分为语法校验（`llm_json_validator.py`）与语义校验（`validate.py`）
- 文档版本升级至 v1.2.4

---

## [1.2.3] - 2026-05-04

### Added
- `prompts/paper_extraction_v1.md`：完整的 72 字段文献结构化提取 Prompt
  - P1/P2 分阶段提取策略
  - 字段置信度分层（高/中/低）
  - 批量处理工作流与人工抽检节点

### Changed
- `DEVELOPMENT_FRAMEWORK.md` 新增第 10.5 节"文献结构化提取 Prompt"
- 文档版本升级至 v1.2.3

---

## [1.2.2] - 2026-05-04

### Added
- 默认领域配置 `domain_configs/comprehensive_literature_analysis.v1.0.0.json`，封装旧版 15 模块 72 字段为 DCS
- 6 份领域受控词表：`study_design_types`、`open_source_status`、`evidence_levels`、`bias_risk_levels`、`time_phases`、`relation_types`
- 完整样本 `samples/by_domain/comprehensive_literature_analysis_10.jsonl`，展示 72 字段全量填充

### Changed
- `DEVELOPMENT_FRAMEWORK.md` 新增第 3.7 节"默认领域配置"，文档版本升级至 v1.2.2
- 72 字段从核心层硬编码迁移为 `domain_specific` 动态注入，核心层保持去领域化

---
 
## [1.0.0] - 2026-05-03
 
### 🎉 首次公开发布
 
#### Added
- 10,000 条符合 TC609-5-2025 标准的文献元数据记录
- 完整 JSON Schema 校验文件（Draft 2020-12）
- 4 份受控词表（学科编码、文献类型、证据等级、关系类型）
- 5 份配套说明文档（README、内容特征、建设过程、应用说明、字段字典）
- 3 份质量追溯文件（质量报告、校验日志、审核流水）
- 3 个工具脚本（校验、统计、迁移）
- 1 份快速上手 Notebook
 
#### Standards Compliance
- ✅ TC609-5-2025-01 《高质量数据集 建设指南》
- ✅ TC609-5-2025-02 《高质量数据集 格式要求》
- ✅ TC609-5-2025-03 《高质量数据集 分类指南》
- ✅ TC609-5-2025-04 《高质量数据集 质量评测规范》
- ✅ NDI-TR-2025-04 《数据基础设施 标识管理规范》
- ✅ GB/T 7408.1-2023 《日期和时间信息交换表示法》
 
#### Quality Metrics
- 格式规范性：96/100
- 数据质量：93/100
- 模型应用：91/100
- 说明文档：94/100
 
---
 
## [0.9.0] - 2025-11-15 (内部预发布)
 
### Changed
- 采用 TC609 双层封装架构
- 原 15 模块字段全量迁移至 `annotation.extended_fields`
- 新增 11 项顶层元数据必填字段
 
### Deprecated
- v0.x 扁平结构不再支持，请使用 `scripts/migrate_from_v0.py` 迁移
 
---
 
## [0.5.0] - 2024-08-01 (内部试标版)
 
### Added
- 初版 15 模块 72 字段定义
- 首批 500 条试标注记录
 
---
 
## 未来版本规划
 
### [1.1.0] - 预计 2026-Q4
- 数据规模扩充至 50,000 条
- 增加多模态字段支持（图表、公式 LaTeX）
- 新增跨语言对照字段
- 支持增量分片（diff 模式）
 
### [2.0.0] - 预计 2027-Q2
- 对接 TC609 下一版本规范
- 引入向量嵌入字段（可选）
- 支持知识图谱直接导出（RDF/OWL）