#!/usr/bin/env python3
"""
literature_dataset - v0.x (原 15 模块扁平结构) → v1.0.0 (TC609 双层封装) 迁移脚本
Usage: python migrate_from_v0.py --input old_records.jsonl --output data/literature_part-00001.jsonl
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path

CST = timezone(timedelta(hours=8))

def gen_id(local_ref_id: str, title: str) -> str:
    """基于 local_ref_id + title 生成稳定的 SHA-256 前 32 位作为全域 id"""
    raw = f"{local_ref_id}::{title}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:32]

def normalize_date(raw) -> str:
    """将 INTEGER 年份或各种日期字符串规范化为 GB/T 7408.1-2023"""
    if raw is None or raw == "":
        return "1900"
    s = str(raw).strip()
    if re.fullmatch(r"\d{4}", s):
        return s
    if re.fullmatch(r"\d{4}-\d{2}", s):
        return s
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return s
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}T.*", s):
        return s
    # 兜底：尝试解析后取 YYYY-MM-DD
    try:
        return datetime.fromisoformat(s).date().isoformat()
    except Exception:
        return re.sub(r"\D", "", s)[:4] or "1900"

def parse_authors(raw: str) -> list[dict]:
    """将 '张三、李四*（*为通讯作者）' 拆为结构化对象数组"""
    if not raw:
        return [{"name": "Unknown"}]
    has_star_notation = "*为通讯作者" in raw or "* 为通讯作者" in raw
    raw = re.sub(r"（\*.*?）|\(\*.*?\)", "", raw)
    parts = re.split(r"[、,，;；]", raw)
    authors = []
    for i, p in enumerate(parts):
        p = p.strip()
        if not p:
            continue
        is_corresponding = p.endswith("*")
        name = p.rstrip("*").strip()
        authors.append({
            "name": name,
            "is_first": i == 0,
            "is_corresponding": is_corresponding if has_star_notation else False,
        })
    if authors and not any(a["is_corresponding"] for a in authors):
        authors[-1]["is_corresponding"] = True  # 默认最后一位为通讯
    return authors or [{"name": "Unknown"}]

def parse_identifier(raw: str) -> dict:
    s = (raw or "").strip()
    if s.lower().startswith("10."):
        return {"type": "DOI", "value": s}
    if s.lower().startswith("arxiv"):
        return {"type": "arXiv", "value": s.split(":", 1)[-1].strip()}
    if re.fullmatch(r"\d{4}\.\d{4,5}", s):
        return {"type": "arXiv", "value": s}
    if re.fullmatch(r"\d{8,13}", s):
        return {"type": "ISBN", "value": s}
    return {"type": "其他", "value": s or "NULL"}

def parse_funding(raw: str) -> list[dict]:
    if not raw or raw.upper() == "NULL":
        return []
    parts = re.split(r"[；;]", raw)
    result = []
    for p in parts:
        p = p.strip()
        m = re.match(r"(.+?)\s*(?:No\.?|编号)[:：]?\s*([\w\-]+)", p)
        if m:
            result.append({"name": m.group(1).strip(), "grant_id": m.group(2).strip()})
        elif p:
            result.append({"name": p})
    return result

def parse_relations(old_relations) -> list[dict]:
    if not old_relations:
        return []
    valid_types = {"isa", "cause_of", "associated_with", "improves", "part_of", "uses", "extends"}
    result = []
    for r in old_relations:
        t = r.get("type", "associated_with")
        if t not in valid_types:
            t = "associated_with"
        result.append({
            "source": r.get("source", ""),
            "target": r.get("target", ""),
            "type": t,
            "strength": max(1, min(10, int(r.get("strength", 5)))),
        })
    return result

def migrate_one(old: dict) -> dict:
    """单条记录迁移"""
    local_ref = old.get("文献ID") or old.get("local_ref_id") or "P000000"
    title = old.get("题目") or old.get("title") or ""
    now = datetime.now(CST).isoformat(timespec="seconds")

    new_rec = {
        "id": gen_id(local_ref, title),
        "data_content": [
            {"media_type": "text", "content_role": "title", "content": title},
        ],
        "original_time": normalize_date(old.get("发表年份") or old.get("publication_date")),
        "last_modified_time": now,
        "version": "1.0.0",
        "license": old.get("license", "开源"),
        "source": old.get("source", "期刊"),
        "source_details": str(old.get("DOI/arXiv编号") or old.get("identifier") or "NULL"),
        "generated_data_indicator": 0,
        "rid": [],
        "annotation": {
            "label": [],
            "annotation_method": old.get("标注方式", "人工标注"),
            "annotator": old.get("标注人员", "专业标注员"),
            "extended_fields": {
                "local_ref_id": local_ref,
                "title": title,
                "authors": parse_authors(old.get("作者", "")),
                "publication_date": normalize_date(old.get("发表年份")),
                "venue": old.get("期刊/会议名称") or "Unknown",
                "identifier": parse_identifier(old.get("DOI/arXiv编号", "")),
                "document_type": old.get("文献类型", "其他"),
            },
        },
        "process_metadata": {
            "record_created_at": normalize_date(old.get("记录创建日期", now)) + ("T00:00:00+08:00" if "T" not in str(old.get("记录创建日期", "")) else ""),
            "record_updated_at": now,
            "analyst_id": old.get("分析师编号", "A000"),
            "quality_flag": int(old.get("数据质量标记", 2)),
            "format_score": 0,
            "data_quality_score": 0,
            "review_status": "待审核",
        },
    }

    # 补齐 extended_fields
    ef = new_rec["annotation"]["extended_fields"]
    label = new_rec["annotation"]["label"]

    if old.get("学科门类"):
        label.append({"category": "discipline", "value": old["学科门类"]})
    if old.get("一级学科/细分方向"):
        label.append({"category": "discipline_sub", "value": old["一级学科/细分方向"]})
    if old.get("关键词标签"):
        kws = [k.strip() for k in re.split(r"[、,，;；]", str(old["关键词标签"])) if k.strip()]
        label.append({"category": "keyword", "value": kws})
    if old.get("证据等级"):
        label.append({"category": "evidence_level", "value": old["证据等级"]})
    if old.get("应用领域"):
        label.append({"category": "application_domain", "value": old["应用领域"]})
    if old.get("时间阶段标签"):
        label.append({"category": "time_phase", "value": old["时间阶段标签"]})

    # 资助
    if old.get("资助来源"):
        ef["funding"] = parse_funding(old["资助来源"])
    if old.get("国家/地区"):
        c = old["国家/地区"]
        mapping = {"中国": "CN", "美国": "US", "英国": "GB", "日本": "JP", "德国": "DE"}
        ef["country"] = mapping.get(c, c if re.fullmatch(r"[A-Z]{2}", c) else None)
        if ef["country"] is None:
            ef.pop("country")
    if old.get("研究机构"):
        ef["institution"] = old["研究机构"]

    # 模块 2-12 映射表
    module_map = {
        "research_background": {
            "领域发展历程": "field_evolution", "研究现状": "current_status",
            "现存问题与挑战": "challenges", "研究必要性": "necessity",
        },
        "picos": {
            "研究对象/问题": "population", "方法/干预措施": "intervention",
            "对照/基线": "comparator", "结果/产出": "outcome", "研究设计类型": "study_design",
        },
        "methodology": {
            "研究设计描述": "design_description", "理论框架": "theoretical_framework",
            "核心技术/算法": "core_technique", "数据收集方式": "data_collection",
            "数据集/语料": "dataset", "分析方法": "analysis_method",
            "效度与信度保障": "validity_reliability", "实验环境": "experiment_environment",
            "是否开源": "open_source",
        },
        "results": {
            "主要发现": "main_findings", "关键数据呈现": "key_data",
            "统计分析结果": "statistical_results",
        },
        "evidence_quality": {
            "证据等级": "evidence_level", "样本量": "sample_size",
            "重复次数/验证方式": "validation", "统计显著性": "significance",
            "偏倚风险": "bias_risk",
        },
        "discussion": {
            "结果解释与讨论": "interpretation", "研究意义": "significance",
            "研究局限性": "limitations", "后续研究建议": "future_suggestions",
        },
        "application_value": {
            "应用场景": "scenarios", "行业影响分析": "industry_impact",
        },
        "future_research": {
            "未来研究问题": "questions", "未来研究方法": "methods", "未来研究领域": "domains",
        },
        "comparative_analysis": {
            "研究假设对比": "hypothesis_comparison", "研究方法对比": "method_comparison",
            "研究结果对比": "result_comparison", "独特贡献": "unique_contribution",
        },
        "critical_evaluation": {
            "研究设计评价": "design_evaluation", "数据分析评价": "analysis_evaluation",
        },
        "reference_analysis": {
            "文献引用广度": "citation_breadth", "高频引用文献": "high_frequency_citations",
        },
    }

    for group_key, field_map in module_map.items():
        group = {}
        for cn, en in field_map.items():
            if old.get(cn):
                group[en] = old[cn]
        if group:
            ef[group_key] = group

    # 评估指标
    if "methodology" in ef and "评估指标" in old:
        metrics = [m.strip() for m in re.split(r"[、,，;；]", str(old["评估指标"])) if m.strip()]
        ef["methodology"]["evaluation_metrics"] = metrics

    # 关系
    if old.get("relations"):
        ef["relations"] = parse_relations(old["relations"])

    return new_rec

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="输入 v0.x JSONL 文件")
    parser.add_argument("--output", required=True, help="输出 v1.0.0 JSONL 文件")
    args = parser.parse_args()

    cnt = 0
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    with open(args.input, encoding="utf-8") as fin, open(args.output, "w", encoding="utf-8") as fout:
        for line in fin:
            line = line.strip()
            if not line:
                continue
            old = json.loads(line)
            new = migrate_one(old)
            fout.write(json.dumps(new, ensure_ascii=False) + "\n")
            cnt += 1

    print(f"✅ 迁移完成：{cnt} 条记录 → {args.output}")

if __name__ == "__main__":
    main()
