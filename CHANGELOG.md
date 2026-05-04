# Changelog
 
本项目严格遵循 [语义化版本 2.0.0](https://semver.org/lang/zh-CN/)。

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