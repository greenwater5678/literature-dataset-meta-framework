# 应用说明
 
> 维度对应：应用说明（TC609《质量评测规范》四维度之一）
 
## 1. 目标应用场景
 
### 🎯 场景一：自动化文献综述生成
输入研究主题，系统自动检索相关文献，提取 PICOS 要素、方法、结果，生成结构化综述初稿。
 
### 🎯 场景二：学科知识图谱构建
基于 `relations` 字段聚合实体关系，构建跨文献的学科概念网络，支持可视化探索。
 
### 🎯 场景三：研究趋势分析
基于 `publication_date` + `keyword` + `time_phase` 标签，分析学科热点演化与技术生命周期。
 
### 🎯 场景四：RAG 检索增强
作为高质量知识库喂给 LLM，显著降低通用场景幻觉率。
 
### 🎯 场景五：证据等级筛选
支持循证医学类应用，按 `evidence_level` 快速筛选高质量研究。
 
## 2. 使用许可
 
本数据集遵循 CC BY 4.0 协议（元数据部分），全文部分遵循各原出版方协议。
 
可做：
- ✅ 学术研究
- ✅ 训练公开或商业 AI 模型
- ✅ 二次分发（需保留版权声明）
 
不可做：
- ❌ 伪造 / 篡改字段内容后分发
- ❌ 冒充官方发布
- ❌ 用于违反原出版方许可的商业用途
 
## 3. 典型调用示例
 
### Python
 
```python
import json
 
# 加载单个分片
records = []
with open("data/literature_part-00001.jsonl", encoding="utf-8") as f:
    for line in f:
        records.append(json.loads(line))
 
# 按学科筛选
cs_papers = [
    r for r in records
    if any(
        lbl["category"] == "discipline_sub" and "0812" in lbl["value"]
        for lbl in r["annotation"]["label"]
    )
]
 
# 提取 PICOS
for p in cs_papers[:5]:
    picos = p["annotation"]["extended_fields"].get("picos", {})
    print(f"{p['annotation']['extended_fields']['title']}")
    print(f"  P: {picos.get('population')}")
    print(f"  I: {picos.get('intervention')}")