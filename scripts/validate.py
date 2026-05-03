#!/usr/bin/env python3
"""
literature_dataset_v1.0.0 - Schema 校验脚本
Usage:
    python validate.py --schema schema/literature.schema.json --data data/*.jsonl
    python validate.py --schema schema/literature.schema.json --data data/ --output quality/validation_log.csv
"""
from __future__ import annotations
import argparse
import csv
import glob
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Iterator

try:
    from jsonschema import Draft202012Validator
except ImportError:
    sys.exit("❌ 请先安装依赖：pip install jsonschema>=4.18")

def iter_records(paths: list[str]) -> Iterator[tuple[str, int, dict]]:
    """遍历所有 jsonl 分片，逐条 yield (path, line_no, record)"""
    files = []
    for p in paths:
        if Path(p).is_dir():
            files.extend(sorted(Path(p).glob("*.jsonl")))
        else:
            files.extend(sorted(glob.glob(p)))
    for fp in files:
        with open(fp, encoding="utf-8") as f:
            for i, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    yield str(fp), i, json.loads(line)
                except json.JSONDecodeError as e:
                    yield str(fp), i, {"__parse_error__": str(e)}

def validate_record(validator: Draft202012Validator, record: dict) -> list[str]:
    if "__parse_error__" in record:
        return [f"JSON 解析失败: {record['__parse_error__']}"]
    errors = sorted(validator.iter_errors(record), key=lambda e: list(e.path))
    return [f"{'/'.join(map(str, e.path))}: {e.message}" for e in errors]

def main():
    parser = argparse.ArgumentParser(description="TC609 文献数据集 Schema 校验")
    parser.add_argument("--schema", required=True, help="Schema 文件路径")
    parser.add_argument("--data", nargs="+", required=True, help="数据文件/目录/glob")
    parser.add_argument("--output", default="validation_log.csv", help="校验日志输出")
    parser.add_argument("--fail-fast", action="store_true", help="遇错即停")
    args = parser.parse_args()

    with open(args.schema, encoding="utf-8") as f:
        schema = json.load(f)
    validator = Draft202012Validator(schema)

    total = pass_cnt = fail_cnt = 0
    log_rows = []
    for path, line_no, record in iter_records(args.data):
        total += 1
        errors = validate_record(validator, record)
        rid = record.get("id", "<missing>")
        local_ref = record.get("annotation", {}).get("extended_fields", {}).get("local_ref_id", "")
        if errors:
            fail_cnt += 1
            log_rows.append({
                "record_id": rid,
                "local_ref_id": local_ref,
                "file": path,
                "line": line_no,
                "validation_time": datetime.now().isoformat(timespec="seconds"),
                "schema_pass": False,
                "error_count": len(errors),
                "issues": " | ".join(errors[:3]),
            })
            print(f"❌ {path}:{line_no} [{rid}] → {len(errors)} 个错误")
            for e in errors[:3]:
                print(f"   • {e}")
            if args.fail_fast:
                break
        else:
            pass_cnt += 1
            log_rows.append({
                "record_id": rid,
                "local_ref_id": local_ref,
                "file": path,
                "line": line_no,
                "validation_time": datetime.now().isoformat(timespec="seconds"),
                "schema_pass": True,
                "error_count": 0,
                "issues": "",
            })

    # 写入 CSV
    if log_rows:
        with open(args.output, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(log_rows[0].keys()))
            writer.writeheader()
            writer.writerows(log_rows)

    # 汇总输出
    print("\n" + "=" * 60)
    print(f"✅ 校验通过: {pass_cnt} / {total}")
    print(f"❌ 校验失败: {fail_cnt} / {total}")
    print(f"📄 日志已写入: {args.output}")
    print("=" * 60)
    sys.exit(0 if fail_cnt == 0 else 1)

if __name__ == "__main__":
    main()
