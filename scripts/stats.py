#!/usr/bin/env python3
"""
literature_dataset_v1.0.0 - 数据集统计分析脚本
Usage: python stats.py --data data/ --output quality/dataset_stats.json
"""
from __future__ import annotations
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

def load_all(data_dir: str):
    for fp in sorted(Path(data_dir).glob("*.jsonl")):
        with open(fp, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    yield json.loads(line)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--output", default="dataset_stats.json")
    args = parser.parse_args()

    total = 0
    source_counter = Counter()
    license_counter = Counter()
    doc_type_counter = Counter()
    discipline_counter = Counter()
    year_counter = Counter()
    modality_counter = Counter()
    keyword_counter = Counter()
    evidence_counter = Counter()
    review_status_counter = Counter()
    score_sum = defaultdict(int)
    score_cnt = defaultdict(int)

    for rec in load_all(args.data):
        total += 1
        source_counter[rec.get("source", "unknown")] += 1
        license_counter[rec.get("license", "unknown")] += 1

        modalities = tuple(sorted({c["media_type"] for c in rec.get("data_content", [])}))
        modality_counter["+".join(modalities)] += 1

        ext = rec.get("annotation", {}).get("extended_fields", {})
        doc_type_counter[ext.get("document_type", "unknown")] += 1

        pub_date = ext.get("publication_date", "")
        if pub_date:
            year_counter[pub_date[:4]] += 1

        for lbl in rec.get("annotation", {}).get("label", []):
            cat, val = lbl.get("category"), lbl.get("value")
            if cat == "discipline_sub" and isinstance(val, str):
                discipline_counter[val] += 1
            elif cat == "keyword":
                vals = val if isinstance(val, list) else [val]
                for v in vals:
                    keyword_counter[v] += 1
            elif cat == "evidence_level" and isinstance(val, str):
                evidence_counter[val] += 1

        pm = rec.get("process_metadata", {})
        review_status_counter[pm.get("review_status", "unknown")] += 1
        for k in ("format_score", "data_quality_score", "model_application_score"):
            if k in pm and isinstance(pm[k], int):
                score_sum[k] += pm[k]
                score_cnt[k] += 1

    stats = {
        "total_records": total,
        "source_distribution": dict(source_counter.most_common()),
        "license_distribution": dict(license_counter.most_common()),
        "document_type_distribution": dict(doc_type_counter.most_common()),
        "discipline_top20": dict(discipline_counter.most_common(20)),
        "year_distribution": dict(sorted(year_counter.items())),
        "modality_distribution": dict(modality_counter.most_common()),
        "keyword_top50": dict(keyword_counter.most_common(50)),
        "evidence_level_distribution": dict(evidence_counter.most_common()),
        "review_status_distribution": dict(review_status_counter.most_common()),
        "average_scores": {
            k: round(score_sum[k] / score_cnt[k], 2) if score_cnt[k] else None
            for k in ("format_score", "data_quality_score", "model_application_score")
        },
    }

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

    print(f"✅ 统计完成，共 {total} 条记录")
    print(f"📊 结果已写入: {args.output}")

if __name__ == "__main__":
    main()
