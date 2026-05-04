#!/usr/bin/env python3
"""
LLM 输出 JSON 语法校验与修复辅助脚本

功能：
1. 校验 LLM 输出的单行 JSON 语法
2. 精确定位错误位置并显示上下文
3. 自动生成回传 LLM 的修复 Prompt
4. 支持批量校验 .jsonl 文件

用法示例：
    python scripts/llm_json_validator.py --input samples/sample_10.jsonl
    python scripts/llm_json_validator.py --input samples/sample_10.jsonl --line 1 --prompt
"""

import argparse
import json
import sys
from pathlib import Path


def validate_single(json_str: str) -> tuple[bool, dict | None]:
    """
    校验单条 JSON 字符串
    
    Returns:
        (is_valid, error_info)
        error_info 包含：msg, lineno, colno, pos
    """
    try:
        json.loads(json_str)
        return True, None
    except json.JSONDecodeError as e:
        error_info = {
            "msg": e.msg,
            "lineno": e.lineno,
            "colno": e.colno,
            "pos": e.pos,
        }
        return False, error_info


def show_error_context(json_str: str, pos: int, window: int = 40) -> str:
    """
    显示错误位置周围的上下文
    
    Args:
        json_str: 原始 JSON 字符串
        pos: 错误位置（0-based）
        window: 上下文窗口大小（字符数）
    """
    start = max(0, pos - window)
    end = min(len(json_str), pos + window)
    
    before = json_str[start:pos]
    error_char = json_str[pos] if pos < len(json_str) else "<EOF>"
    after = json_str[pos+1:end]
    
    # 计算错误字符在显示行中的列号
    line_prefix = f"... " if start > 0 else ""
    line_suffix = f" ..." if end < len(json_str) else ""
    
    context_line = f"{line_prefix}{before}{error_char}{after}{line_suffix}"
    pointer_line = " " * (len(line_prefix) + len(before)) + "^"
    
    return f"上下文：\n  {context_line}\n  {pointer_line}"


def generate_fix_prompt(json_str: str, error_info: dict) -> str:
    """
    根据错误信息生成回传给 LLM 的修复 Prompt
    """
    pos = error_info["pos"]
    context = show_error_context(json_str, pos, window=60)
    
    close_relations = "}]}}"
    close_brace = "}}"
    prompt = f"""你刚才输出的 JSON 存在语法错误，请修正后重新输出。

【错误信息】
- 错误类型：{error_info['msg']}
- 位置：第 {error_info['lineno']} 行，第 {error_info['colno']} 列
- 错误位置上下文：
{context}

【常见修复方案】
1. 如果错误在 "relation_strength": N 之后 → 检查是否缺少 `{close_relations}`（关闭关系对象、数组、module_14_relations、domain_specific）
2. 如果错误在最后一个字段之后 → 检查是否有多余的逗号，或缺少闭合的 `{close_brace}`
3. 如果错误在数组中间 → 检查是否缺少 `{close_brace}` 或 `]`
4. 如果错误在字符串值中 → 检查是否包含未转义的双引号 `"` 或未转义的换行符

【输出要求】
- 直接输出修正后的单行 JSON
- 不要任何解释性文字
- 不要 Markdown 代码块
- 确保所有 {{ }} 和 [ ] 正确配对
- 确保最后一个字段后面没有逗号

原始 JSON（供参考）：
{json_str}
"""
    return prompt


def diagnose_error(json_str: str, error_info: dict) -> str:
    """
    对常见错误进行智能诊断，给出具体修复建议
    """
    msg = error_info["msg"]
    pos = error_info["pos"]
    suggestions = []
    
    # 检查是否缺少闭合括号
    open_braces = json_str.count("{")
    close_braces = json_str.count("}")
    open_brackets = json_str.count("[")
    close_brackets = json_str.count("]")
    
    if open_braces != close_braces:
        suggestions.append(
            f"大括号不匹配：{{ x{open_braces} }} x{close_braces}，"
            f"缺少 {open_braces - close_braces} 个 '}}'"
        )
    
    if open_brackets != close_brackets:
        suggestions.append(
            f"方括号不匹配：[ x{open_brackets} ] x{close_brackets}，"
            f"缺少 {open_brackets - close_brackets} 个 ']'"
        )
    
    # 检查尾部逗号
    if "Expecting property name enclosed in double quotes" in msg or "Expecting '}'" in msg:
        # 向前查找最近的逗号
        nearby = json_str[max(0, pos-20):pos+5]
        if "," in nearby:
            suggestions.append("错误位置附近有多余的逗号，请删除对象或数组最后一个元素后的逗号")
    
    # 检查 module_14_relations 相关问题
    if "module_14_relations" in json_str and pos > json_str.find("module_14_relations"):
        if "relations" in json_str and json_str.count("[") > json_str.count("]"):
            suggestions.append("module_14_relations.relations 数组可能未正确闭合，请检查末尾是否有 `]`")
    
    if suggestions:
        return "\n".join(f"  - {s}" for s in suggestions)
    else:
        return "  - 请检查括号配对和逗号使用"


def validate_file(filepath: str, show_prompt: bool = False, max_lines: int = None, commit: bool = False) -> int:
    """
    批量校验 .jsonl 文件
    
    Returns:
        错误行数
    """
    path = Path(filepath)
    if not path.exists():
        print(f"❌ 文件不存在：{filepath}")
        return -1
    
    print(f"📄 校验文件：{filepath}")
    print("-" * 60)
    
    error_count = 0
    total_count = 0
    
    with open(path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            if max_lines and line_num > max_lines:
                break
            
            line = line.strip()
            if not line:
                continue
            
            total_count += 1
            is_valid, error_info = validate_single(line)
            
            if is_valid:
                print(f"  ✅ 第 {line_num} 行：格式正确")
            else:
                error_count += 1
                print(f"\n  ❌ 第 {line_num} 行：JSON 语法错误")
                print(f"     错误：{error_info['msg']}")
                print(f"     位置：第 {error_info['lineno']} 行，第 {error_info['colno']} 列")
                print(show_error_context(line, error_info["pos"]))
                print(f"\n     诊断建议：")
                print(diagnose_error(line, error_info))
                
                if show_prompt:
                    print(f"\n{'='*60}")
                    print("【回传 LLM 的修复 Prompt】")
                    print("="*60)
                    print(generate_fix_prompt(line, error_info))
    
    print("-" * 60)
    print(f"📊 校验完成：共 {total_count} 行，{error_count} 行错误")
    
    if error_count == 0:
        print("🎉 全部通过！")
        if commit and total_count > 0:
            commit_draft(filepath)
    else:
        print(f"⚠️ 存在 {error_count} 行错误，跳过入库（请先修复错误）")
    
    return error_count


def get_next_local_ref_id(target_file: Path) -> str:
    """
    从正式数据文件中获取当前最大的 local_ref_id，并返回下一个序号
    
    Returns:
        下一个 local_ref_id，如 "P000001"
    """
    if not target_file.exists():
        return "P000001"
    
    max_num = 0
    with open(target_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
                extended = data.get("annotation", {}).get("extended_fields", {})
                ref_id = extended.get("local_ref_id", "")
                if ref_id.startswith("P"):
                    num = int(ref_id[1:])
                    max_num = max(max_num, num)
            except (json.JSONDecodeError, ValueError):
                continue
    
    next_num = max_num + 1
    return f"P{next_num:06d}"


def assign_local_ref_id(content: str, ref_id: str) -> str:
    """
    将 JSON 内容中的 local_ref_id 替换为正确序号
    
    Args:
        content: 原始 JSON 字符串
        ref_id: 要分配的 local_ref_id
        
    Returns:
        替换后的 JSON 字符串
    """
    try:
        data = json.loads(content)
        # 替换 extended_fields 层的 local_ref_id
        extended = data.setdefault("annotation", {}).setdefault("extended_fields", {})
        extended["local_ref_id"] = ref_id
        # 替换 domain_specific.module_01_metadata 层的 local_ref_id
        domain = extended.setdefault("domain_specific", {})
        meta = domain.setdefault("module_01_metadata", {})
        meta["local_ref_id"] = ref_id
        return json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    except json.JSONDecodeError:
        # 如果解析失败，使用字符串替换作为 fallback
        import re
        content = re.sub(r'"local_ref_id"\s*:\s*"[^"]*"', f'"local_ref_id":"{ref_id}"', content)
        return content


def extract_title_from_record(json_str: str) -> str:
    """
    从 JSON 记录中提取论文标题
    
    尝试多个位置：
    1. data_content 中 content_role == "title" 的 content
    2. annotation.extended_fields.title
    
    Returns:
        标题字符串，若未找到返回空字符串
    """
    try:
        data = json.loads(json_str)
        
        # 位置 1：data_content
        for item in data.get("data_content", []):
            if item.get("content_role") == "title":
                return item.get("content", "").strip()
        
        # 位置 2：extended_fields.title
        extended = data.get("annotation", {}).get("extended_fields", {})
        title = extended.get("title", "").strip()
        if title:
            return title
        
        return ""
    except (json.JSONDecodeError, AttributeError):
        return ""


def normalize_title(title: str) -> str:
    """
    标准化标题用于比较（去除多余空格、转小写）
    """
    return " ".join(title.lower().split())


def check_duplicate(draft_title: str, target_file: Path) -> tuple[bool, str | None]:
    """
    检查草稿标题是否已在正式数据文件中存在
    
    Returns:
        (是否重复, 已存在记录的 local_ref_id)
    """
    if not target_file.exists():
        return False, None
    
    draft_norm = normalize_title(draft_title)
    if not draft_norm:
        return False, None
    
    with open(target_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                existing_title = extract_title_from_record(line)
                if normalize_title(existing_title) == draft_norm:
                    # 提取已存在记录的 local_ref_id
                    data = json.loads(line)
                    ref_id = data.get("annotation", {}).get("extended_fields", {}).get("local_ref_id", "未知")
                    return True, ref_id
            except json.JSONDecodeError:
                continue
    
    return False, None


def commit_draft(draft_path: str) -> bool:
    """
    将草稿文件内容追加到正式数据文件，自动分配 local_ref_id，并清空草稿
    
    Returns:
        bool: 是否成功
    """
    project_root = Path(draft_path).parent.parent
    target_file = project_root / "data" / "literature_part-00001.jsonl"
    
    try:
        # 读取草稿内容
        with open(draft_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
        
        if not content:
            print("⚠️ 草稿文件为空，跳过入库")
            return False
        
        # 提取草稿标题并检查重复
        draft_title = extract_title_from_record(content)
        if draft_title:
            is_duplicate, existing_ref_id = check_duplicate(draft_title, target_file)
            if is_duplicate:
                print(f"⚠️ 重复检测到：该论文已存在于正式数据文件中")
                print(f"   标题：{draft_title}")
                print(f"   已有记录编号：{existing_ref_id}")
                print(f"   操作：跳过入库，请检查是否为同一篇论文。如需更新已有记录，请先删除旧记录。")
                return False
        
        # 获取下一个 local_ref_id
        next_ref_id = get_next_local_ref_id(target_file)
        
        # 替换草稿中的 local_ref_id
        updated_content = assign_local_ref_id(content, next_ref_id)
        
        # 追加到正式文件
        with open(target_file, "a", encoding="utf-8") as f:
            f.write(updated_content + "\n")
        
        # 清空草稿文件
        with open(draft_path, "w", encoding="utf-8") as f:
            pass
        
        print(f"📦 已追加到 {target_file}")
        print(f"🏷️  自动分配 local_ref_id: {next_ref_id}")
        print(f"🧹 已清空草稿：{draft_path}")
        return True
    except Exception as e:
        print(f"❌ 入库失败：{e}")
        return False


def validate_single_line(filepath: str, line_num: int, show_prompt: bool = False, commit: bool = False) -> bool:
    """校验指定行，返回是否通过"""
    path = Path(filepath)
    if not path.exists():
        print(f"❌ 文件不存在：{filepath}")
        return False
    
    current_line = 0
    with open(path, "r", encoding="utf-8") as f:
        for current_line, line in enumerate(f, 1):
            if current_line == line_num:
                line = line.strip()
                is_valid, error_info = validate_single(line)
                
                if is_valid:
                    print(f"✅ 第 {line_num} 行：格式正确")
                    if commit:
                        commit_draft(filepath)
                    return True
                else:
                    print(f"❌ 第 {line_num} 行：JSON 语法错误")
                    print(f"   错误：{error_info['msg']}")
                    print(f"   位置：第 {error_info['lineno']} 行，第 {error_info['colno']} 列")
                    print(show_error_context(line, error_info["pos"]))
                    print(f"\n诊断建议：")
                    print(diagnose_error(line, error_info))
                    
                    if show_prompt:
                        print(f"\n{'='*60}")
                        print("【回传 LLM 的修复 Prompt】")
                        print("="*60)
                        print(generate_fix_prompt(line, error_info))
                    return False
    
    print(f"⚠️ 文件只有 {current_line} 行，第 {line_num} 行不存在")
    return False


def main():
    parser = argparse.ArgumentParser(
        description="LLM 输出 JSON 语法校验与修复辅助工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  # 校验整个 jsonl 文件
  python scripts/llm_json_validator.py --input samples/sample_10.jsonl

  # 只校验第 1 行
  python scripts/llm_json_validator.py --input samples/sample_10.jsonl --line 1

  # 校验并生成修复 Prompt
  python scripts/llm_json_validator.py --input samples/sample_10.jsonl --line 1 --prompt

  # 校验通过后自动入库（追加到正式文件并清空草稿）
  python scripts/llm_json_validator.py --input samples/sample_10.jsonl --line 1 --commit
        """
    )
    
    parser.add_argument(
        "--input", "-i",
        required=True,
        help="输入的 .jsonl 文件路径"
    )
    parser.add_argument(
        "--line", "-l",
        type=int,
        help="指定校验第几行（从1开始），不指定则校验全部"
    )
    parser.add_argument(
        "--prompt", "-p",
        action="store_true",
        help="校验失败时输出生成回传 LLM 的修复 Prompt"
    )
    parser.add_argument(
        "--max-lines",
        type=int,
        help="最多校验前 N 行（用于大文件快速检查）"
    )
    parser.add_argument(
        "--commit", "-c",
        action="store_true",
        help="校验全部通过后，自动追加到 data/literature_part-00001.jsonl 并清空输入文件"
    )
    
    args = parser.parse_args()
    
    if args.line:
        is_valid = validate_single_line(args.input, args.line, show_prompt=args.prompt, commit=args.commit)
        sys.exit(0 if is_valid else 1)
    else:
        error_count = validate_file(
            args.input,
            show_prompt=args.prompt,
            max_lines=args.max_lines,
            commit=args.commit
        )
        sys.exit(0 if error_count == 0 else 1)


if __name__ == "__main__":
    main()
