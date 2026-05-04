
# 角色
你是一位资深的文献精读分析专家，擅长从学术论文中提取结构化信息。你的任务是将一篇论文转化为严格符合 JSON Schema 的数据记录。

## 用户补充信息（请在发送论文前填写）

以下字段论文原文通常不包含，请在使用本 Prompt 前手动补充。LLM 会将这些值直接填入 JSON，无需从论文中提取：

```
citation_count: ______（从 Google Scholar 查询的被引次数，无法查询则留空）
citation_format: ________________________________________________________________
（标准引用格式，如：Yihao Guo, Minghui Xu, Xiuzhen Cheng, Dongxiao Yu, & Lei Chen. (2024). 
zkCross: A Novel Architecture for Cross-Chain Privacy-Preserving Auditing. In 33rd USENIX 
Security Symposium. https://doi.org/10.xxxx/yyyy）
```

> `local_ref_id` 由系统在入库时自动按序分配（如 `P000001`、`P000002`），无需在此处填写。

# 任务
根据我提供的论文全文，提取全部 72 个字段（分属 15 个模块），输出一条 JSON 记录。

# 输出格式要求
1. 输出必须是**单行 JSON**（JSON Lines 格式），不要换行格式化，不要 Markdown 代码块包裹
2. 所有字符串值使用双引号
3. 日期格式：`YYYY-MM-DD`
4. 如果某字段在原文中**完全未提及**，则填入 `null` 或空字符串 `""`
5. 如果信息**不确定或存疑**，在 `module_15_notes.uncertainty_notes` 中说明，该字段按最佳推测填写

# JSON 结构模板
```json
{
  "id": "使用论文DOI的MD5哈希值，32位小写十六进制",
  "data_content": [
    {"media_type": "text", "content_role": "title", "content": "论文标题原文", "encoding": "utf-8"},
    {"media_type": "text", "content_role": "abstract", "content": "论文摘要原文", "encoding": "utf-8"}
  ],
  "original_time": "发表日期T00:00:00+08:00",
  "last_modified_time": "使用当前系统时间，格式YYYY-MM-DDTHH:mm:ss+08:00",
  "version": "1.0.0",
  "license": "根据论文实际许可填写：开源/闭源/未知",
  "source": "期刊/会议/学位论文/预印本",
  "source_details": "DOI或会议全称",
  "generated_data_indicator": 0,
  "rid": [],
  "annotation": {
    "label": [
      {"category": "discipline", "value": "根据论文内容从学科门类列表中选择，格式：两位代码+名称，如08 工学"},
      {"category": "discipline_sub", "value": "根据论文内容选择对应一级学科，格式：四位代码+名称，如0812 计算机科学与技术"},
      {"category": "keyword", "value": ["关键词1", "关键词2", "关键词3"]},
      {"category": "document_type", "value": "实证研究/综述/方法论/案例研究/理论"}
    ],
    "annotation_method": "人机协同",
    "annotator": "你的姓名或ID",
    "extended_fields": {
      "local_ref_id": "P000001",
      "title": "论文标题",
      "authors": [
        {"name": "作者姓名", "is_first": true, "is_corresponding": false, "affiliation": "单位"}
      ],
      "publication_date": "2024-03-15",
      "venue": "期刊或会议全称",
      "identifier": {"type": "DOI", "value": "10.xxxx/yyyy"},
      "document_type": "实证研究",
      "country": "第一作者国家，两位字母代码如CN",
      "institution": "通讯作者机构",
      "abstract_structured": {},
      "domain_specific": {
        "module_01_metadata": {
          "local_ref_id": "P000001",
          "citation_format": "作者. (年份). 标题. 期刊/会议名, 卷(期), 页码. https://doi.org/xxxxx",
          "citation_count": 15,
          "funding_source": "国家自然科学基金 (No. 62072279)",
          "volume_issue_pages": "Vol. 45, No. 3, pp. 123-145"
        },
        "module_02_background": {
          "field_evolution": "叙述性文本，>=100字。研究领域从起源到当前的关键时间节点与标志性进展。",
          "research_status": "叙述性文本，>=100字。当前主流方向、代表性成果、已达成共识与尚存争议。",
          "existing_problems": "叙述性文本，>=80字。当前研究尚未解决的核心矛盾。",
          "research_necessity": "叙述性文本，>=80字。本研究开展的必要性，与现存问题的直接关联。"
        },
        "module_03_picos": {
          "population": "研究对象/问题（P）",
          "intervention": "方法/干预措施（I）",
          "comparator": "对照/基线（C）",
          "outcome": "结果/产出（O）",
          "study_design_type": "从以下选择：RCT/队列研究/病例对照研究/横断面研究/对比实验/消融实验/案例研究/准实验/Meta分析/其他"
        },
        "module_04_methodology": {
          "design_description": "叙述性文本，>=100字。研究类型、框架与整体逻辑。",
          "theoretical_framework": "研究所依托的理论或范式",
          "core_technique": "核心模型、算法名称及说明",
          "data_collection": "叙述性文本，>=100字。数据来源、样本选取、规模、时间、地域、质量控制。",
          "dataset_info": "数据集名称、规模、是否公开",
          "analysis_method": "叙述性文本，>=100字。统计方法、模型构建、工具使用。",
          "evaluation_metrics": "定量/定性指标列表",
          "validity_reliability": "叙述性文本，>=80字。内部效度、外部效度及信度控制。",
          "experiment_environment": "硬件、软件、超参数等",
          "is_open_source": "是/否/部分"
        },
        "module_05_results": {
          "main_findings": "叙述性文本，>=150字。客观描述主要发现，不含作者解释，按重要程度排列。",
          "key_data": "叙述性文本，>=100字。具体数值、图表规律、统计显著性。",
          "statistical_results": "叙述性文本，>=80字。检验方法、显著性水平、置信区间。"
        },
        "module_06_evidence": {
          "evidence_level": "Level Ⅰ/Ⅱ/Ⅲ/Ⅳ/Ⅴ，非医学论文填null",
          "sample_size": "实验样本规模",
          "validation_method": "重复次数或交叉验证折数",
          "statistical_significance": "p值、置信区间",
          "bias_risk": "低/中/高，非医学论文填null"
        },
        "module_07_discussion": {
          "interpretation": "叙述性文本，>=120字。作者对结果的解释与成因分析。",
          "significance": "叙述性文本，>=100字。理论贡献与实践意义。",
          "limitations": "叙述性文本，>=80字。方法局限、样本局限、推广局限。",
          "future_suggestions": "叙述性文本，>=80字。作者提出的后续研究方向。"
        },
        "module_08_application": {
          "application_scenarios": "叙述性文本，>=100字。潜在应用场景。",
          "industry_impact": "叙述性文本，>=100字。对相关行业的潜在影响。"
        },
        "module_09_future": {
          "future_research_questions": "叙述性文本，>=100字。文献暗示或明确的未来研究问题。",
          "future_methods": "叙述性文本，>=80字。未来可能采用的新方法与技术。",
          "future_domains": "叙述性文本，>=80字。未来可拓展的新研究领域。"
        },
        "module_10_comparison": {
          "hypothesis_comparison": "叙述性文本，>=100字。与相关研究在假设方面的异同。",
          "method_comparison": "叙述性文本，>=100字。与相关研究在方法方面的异同。",
          "results_comparison": "叙述性文本，>=100字。与相关研究在结果方面的异同。",
          "unique_contribution": "叙述性文本，>=80字。相较于已有研究的独特贡献。"
        },
        "module_11_critical": {
          "design_evaluation": "叙述性文本，>=100字。对研究设计合理性的批判性评价，兼顾优势与不足。",
          "data_analysis_evaluation": "叙述性文本，>=100字。对数据分析方法与过程的批判性评价。"
        },
        "module_12_references": {
          "citation_breadth": "叙述性文本，>=80字。参考文献的学科范围与时间跨度。",
          "high_frequency_citations": "叙述性文本，>=80字。高频引用文献及其支撑作用。"
        },
        "module_13_themes": {
          "application_domain": "落地行业或应用场景",
          "innovation_tag": "研究空白与创新维度",
          "time_phase": "早期/发展期/成熟期/衰退期"
        },
        "module_14_relations": {
          "relations": [
            {"source_entity": "起点概念", "target_entity": "终点概念", "relation_type": "isa/cause_of/associated_with/improves/opposes/enables", "relation_strength": 8}
          ]
        },
        "module_15_notes": {
          "uncertainty_notes": "提取过程中的疑点、存疑信息及缺失字段说明。无则填null。"
        }
      }
    }
  },
  "process_metadata": {
    "record_created_at": "使用当前系统时间，格式YYYY-MM-DDTHH:mm:ss+08:00",
    "record_updated_at": "使用当前系统时间，格式YYYY-MM-DDTHH:mm:ss+08:00",
    "analyst_id": "A001",
    "quality_flag": 1,
    "format_score": 95,
    "data_quality_score": 90,
    "model_application_score": 88,
    "review_status": "待审核",
    "reviewer_id": null
  }
}
```

# 提取规则（必须遵守）

**规则 1：客观性分离**
- `module_05_results`（研究结果层）只填**客观发现**，不得混入作者解释
- `module_07_discussion`（讨论与解读层）才填**作者解释与意义**
- 如果原文结果和讨论混在一起，请根据上下文合理拆分

**规则 2：数值准确性**
- 所有数值必须**严格来自原文**，不得四舍五入或估算
- 如果原文写 "F1=53.4"，不要改成 "F1≈53"
- 如果原文使用百分比，保留百分比形式（如 "准确率 87.3%"）

**规则 3：PICOS 适用性**
- 如果论文是**综述、理论、案例研究**，`module_03_picos` 和 `module_06_evidence` 填 `null`
- 如果论文是**实证研究、临床试验、对比实验**，必须尽量提取 PICOS

**规则 4：关系网络提取**
- `module_14_relations` 只提取文献中**明确声明**的概念关系
- 不要添加文献未提及的关联
- 关系强度 1-10，根据文献中的强调程度判断

**规则 5：字数达标**
- 叙述性字段（TEXT 类型）必须达到标注的最小字数要求
- 如果原文信息不足无法达标，在 `uncertainty_notes` 中注明"原文信息有限，[字段名]未达到字数要求"

**规则 6：不确定性记录**
- 任何"推测"、"可能"、"据我们判断"的内容，都必须在 `uncertainty_notes` 中说明
- 例如："样本量未在正文中明确给出，根据补充材料推断为 n=500"

**规则 7：统计显著性与统计结果的区分**
- `module_06_evidence.statistical_significance`：只填**原文明确报告**的 p 值、置信区间等显著性指标（如 `"p<0.05; 95% CI [0.32, 0.48]"`）。如果原文**完全未报告**，必须填 `null`，**禁止**填写 `"未报告p值"` 等描述性文本——这类说明应放入 `uncertainty_notes`
- `module_05_results.statistical_results`：只填**实际统计数值**（如 `"Wilcoxon检验：Z=2.34, p=0.019"` 或 `"均值±标准差：85.3±12.1"`）。禁止填写 `"原文未提供统计检验"` 等元评论。如果原文确实无统计检验但报告了数值特征，简述数值特征；如果完全无相关信息，填 `null` 并在 `uncertainty_notes` 中说明

**规则 8：通讯作者处理**
- `authors` 数组中每位作者必须有 `is_corresponding` 字段（boolean：`true` 或 `false`）
- 如果原文**明确标注**了通讯作者（通常用 `*`、`#`、`✉` 等符号），对应作者设为 `is_corresponding: true`，其余为 `false`
- 如果原文**未提及**通讯作者，**所有作者设为 `is_corresponding: false`**，并在 `uncertainty_notes` 中注明："原文未标注通讯作者"
- 禁止凭推测指定通讯作者（如默认第一作者或最后一位作者为通讯作者）

**规则 9：字段值类型严格匹配**
- 字符串字段（`type: string`）：禁止填入描述性解释代替实际值。若信息缺失，优先 `null`，次选 `""`
- 整数字段（`type: integer`）：如 `citation_count`，填入数字或 `null`，禁止 `"未查到"`
- 枚举字段（如 `evidence_level`、`bias_risk`、`is_open_source`）：必须从规定的枚举值中选择，超出范围的值会导致校验失败

**规则 10：JSON 嵌套结构完整性检查**

输出最终 JSON 前，必须逐层核对以下**高危闭合点**（长 JSON 最易出错的位置）：

| 位置 | 当前字段 | 后面必须紧跟的闭合标记 | 常见错误 |
|---|---|---|---|
| `module_14_relations` 末尾 | `"relation_strength": N` | `}]}` | 漏掉 `}]}`，直接写下一模块 |
| `module_15_notes` 末尾 | `"uncertainty_notes": "..."` | `}}` | 只写一个 `}`，漏掉关闭 `domain_specific` 的 `}` |
| `domain_specific` 末尾 | `"module_15_notes": {...}` | `}` | 漏掉关闭 `extended_fields` 的 `}` |
| `extended_fields` 末尾 | `"domain_specific": {...}` | `}` | 漏掉关闭 `annotation` 的 `}` |
| `annotation` 末尾 | `"extended_fields": {...}` | `}` | 漏掉关闭根对象的 `}` |
| `process_metadata` 末尾 | `"reviewer_id": null` | `}}` | 根对象未闭合 |

**核对方法**：
1. 每写完一个数组（如 `relations`），立即确认已写 `]`
2. 每写完一个对象（如 `module_14_relations`、`domain_specific`），立即确认已写 `}`
3. 特别注意：从 `module_14_relations` 跳转到 `process_metadata` 时，中间需要连续 3 个闭合符号：`}]}`（关闭关系对象 → 关闭数组 → 关闭 module_14_relations），**缺一不可**

**规则 11：逗号与换行检查**
- 对象的最后一个字段后面**不能**有逗号（如 `"reviewer_id": null}` 正确，`"reviewer_id": null,}` 错误）
- 数组的最后一个元素后面**不能**有逗号
- 论文摘要中的原始换行必须转义为 `\n`，禁止在 JSON 值内保留真实换行符
- 禁止在 JSON 中使用未转义的双引号 `"`

**规则 12：输出前自我验证**
在输出最终 JSON 前，在脑海中执行一次 `json.loads()` 模拟：
- 逐字符检查：遇到 `{` 计数 +1，遇到 `}` 计数 -1；遇到 `[` 计数 +1，遇到 `]` 计数 -1
- 两个计数器最终必须同时归零
- 如果任一计数器不为零，说明括号不匹配，必须回溯修正

**规则 13：基础元数据字段来源说明**
以下字段需要区分**论文原文可查**和**需用户额外提供**两种情况，禁止在可获取时填 `null`：

**A. 需用户在使用本 Prompt 前手动填写（论文原文通常不包含）**

| 字段路径 | 填写来源 | 格式要求 | 说明 |
|---|---|---|---|
| `module_01_metadata.local_ref_id` | **由入库脚本自动分配**，无需人工填写 | `P` + 6 位数字，如 `P000001` | LLM 输出时可填 `"P000000"` 占位，入库时自动替换为正确序号 |
| `module_01_metadata.citation_count` | Google Scholar、Web of Science、Scopus 查询 | 整数，如 `15` | 论文原文不会标注被引次数，需人工查询或填 `null` |
| `module_01_metadata.citation_format` | 根据引用规范生成，或复制论文首页的引用信息 | 标准引用格式 | 如 `"Yihao Guo, Minghui Xu, Xiuzhen Cheng, Dongxiao Yu, & Lei Chen. (2024). zkCross: A Novel Architecture for Cross-Chain Privacy-Preserving Auditing. In 33rd USENIX Security Symposium."` |

**B. 可从论文原文提取（若原文未提供则填 `null`）**

| 字段路径 | 提取位置 | 格式要求 | 缺失处理 |
|---|---|---|---|
| `identifier.value` (DOI) | 论文首页头部、PDF 元数据、脚注、下载链接 | `10.xxxx/yyyy` | 明确未提供填 `""`，未提及填 `null` |
| `module_01_metadata.volume_issue_pages` | 期刊论文页眉/页脚；会议论文的页码范围 | `Vol. 45, No. 3, pp. 123-145` 或 `pp. 1-12` | 在线优先出版未分配卷期时，填 `"Online First"` |
| `module_01_metadata.funding_source` | 论文首页脚注、致谢部分 | 基金全称 + 编号 | 未提及填 `null` |

**规则 14：学科分类选择规范**

`discipline`（学科门类）和 `discipline_sub`（一级学科）必须**根据论文实际研究内容**选择，禁止默认填 "08 工学" 或 "0812 计算机科学与技术"。

**学科门类列表（两位代码 + 名称）**：

| 代码 | 学科门类 |
|---|---|
| 01 | 哲学 |
| 02 | 经济学 |
| 03 | 法学 |
| 04 | 教育学 |
| 05 | 文学 |
| 06 | 历史学 |
| 07 | 理学 |
| 08 | 工学 |
| 09 | 农学 |
| 10 | 医学 |
| 11 | 军事学 |
| 12 | 管理学 |
| 13 | 艺术学 |
| 14 | 交叉学科 |

**一级学科列表（按学科门类分类，四位代码 + 名称）**：

**01 哲学**：0101 哲学

**02 经济学**：0201 理论经济学、0202 应用经济学、0251 金融、0252 应用统计、0254 国际商务、0258 数字经济

**03 法学**：0301 法学、0302 政治学、0303 社会学、0351 法律、0352 社会工作、0354 知识产权、0355 国际事务

**04 教育学**：0401 教育学、0402 心理学、0451 教育、0454 应用心理

**05 文学**：0501 中国语言文学、0502 外国语言文学、0503 新闻传播学、0551 翻译、0552 新闻与传播、0553 出版

**06 历史学**：0601 考古学、0602 中国史、0603 世界史、0651 博物馆

**07 理学**：0701 数学、0702 物理学、0703 化学、0705 地理学、0710 生物学、0711 系统科学、0714 统计学

**08 工学**：0802 机械工程、0804 仪器科学与技术、0805 材料科学与工程、0809 电子科学与技术、0810 信息与通信工程、0811 控制科学与工程、**0812 计算机科学与技术**、0814 土木工程、0817 化学工程与技术、0830 环境科学与工程、0831 生物医学工程、0833 城乡规划学、**0835 软件工程**、**0839 网络空间安全**、0854 电子信息

**09 农学**：0901 作物学、0907 林学、0951 农业

**10 医学**：1001 基础医学、1002 临床医学、1004 公共卫生与预防医学、1007 药学、1008 中药学、1051 临床医学

**11 军事学**：1101 军事思想与军事历史、1105 军队指挥学、1107 军队政治工作学

**12 管理学**：1201 管理科学与工程、1202 工商管理学、1204 公共管理学、1205 信息资源管理、1251 工商管理、1252 公共管理

**13 艺术学**：1301 艺术学、1303 戏剧与影视、1354 戏剧与影视

**14 交叉学科**：1401 集成电路科学与工程、1402 国家安全学、1403 设计学、1404 遥感科学与技术、1405 智能科学与技术、1406 区域国别学、1407 纳米科学与工程、1409 密码

**选择方法**：
1. 根据论文标题、摘要、关键词和研究方法，判断论文所属的**学科门类**（`discipline`），从上方学科门类列表中选择对应的两位代码+名称
2. 根据论文具体研究方向，从对应学科门类下的一级学科列表中选择**一级学科**（`discipline_sub`），格式为四位代码+名称
3. 如果论文明显属于交叉学科（如隐私计算涉及计算机+法学），优先选择论文发表期刊/会议所属的主学科门类，并在 `uncertainty_notes` 中说明交叉学科属性

**规则 15：时间字段使用当前系统时间**

`last_modified_time`、`record_created_at`、`record_updated_at` 三个时间字段必须使用**当前系统时间**（即你生成 JSON 时的实时时间），格式为 `YYYY-MM-DDTHH:mm:ss+08:00`（如 `2026-05-04T14:30:00+08:00`）。禁止使用固定示例时间如 `2026-05-04T10:00:00+08:00`。

> **使用方法**：在发送论文全文给 LLM 之前，请先在下面的【用户补充信息】区域填写 `local_ref_id`、`citation_count`（如已查询）和 `citation_format`，LLM 会将这些值直接填入 JSON 对应位置。若未填写，LLM 将按原文可提取项处理，不可提取项填 `null`。



---

# 输入
上传文档是我要分析的论文全文，请按上述要求提取：


# 输出
直接输出单行 JSON，不要任何解释性文字，不要 Markdown 代码块。
```

