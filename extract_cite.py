import json
with open("data/literature_part-00001.jsonl", "r", encoding="utf-8") as f:
    line = f.readline().strip()
    data = json.loads(line)
    ext = data.get("annotation", {}).get("extended_fields", {})
    meta = ext.get("domain_specific", {}).get("module_01_metadata", {})
    cf = meta.get("citation_format", "N/A")
    cc = meta.get("citation_count")
    print("citation_format:", cf if cf else "[empty]")
    print("citation_count:", cc if cc is not None else "null")
