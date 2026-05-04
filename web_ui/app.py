#!/usr/bin/env python3
"""
论文数据提取 Web 交互界面
本地 Flask 服务，集成现有工作流脚本

启动方式:
    python web_ui/app.py
    然后浏览器访问 http://localhost:5000
"""

import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, render_template, request

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
DATA_FILE = PROJECT_ROOT / "data" / "literature_part-00001.jsonl"
DRAFT_FILE = PROJECT_ROOT / "samples" / "sample_10.jsonl"
PROMPT_FILE = PROJECT_ROOT / "prompts" / "paper_extraction_v1.md"
VALIDATOR_SCRIPT = PROJECT_ROOT / "scripts" / "llm_json_validator.py"

app = Flask(__name__, template_folder="templates", static_folder="static")


def read_prompt_template() -> str:
    """读取 Prompt 模板"""
    try:
        with open(PROMPT_FILE, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"读取 Prompt 模板失败: {e}"


def normalize_title(title: str) -> str:
    """标准化标题用于重复检测"""
    if not title:
        return ""
    return re.sub(r'\s+', ' ', title.strip().lower())


def check_duplicate_by_title(title: str) -> tuple[bool, str | None]:
    """
    根据论文标题检查是否已存在于正式数据文件中
    返回: (是否重复, 已有记录的 local_ref_id)
    """
    if not title.strip() or not DATA_FILE.exists():
        return False, None
    
    draft_norm = normalize_title(title)
    
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    # 尝试从 data_content 提取标题
                    existing_title = ""
                    for item in data.get("data_content", []):
                        if item.get("content_role") == "title":
                            existing_title = item.get("content", "")
                            break
                    # 备选：从 extended_fields 提取
                    if not existing_title:
                        existing_title = data.get("annotation", {}).get("extended_fields", {}).get("title", "")
                    
                    if normalize_title(existing_title) == draft_norm:
                        ref_id = data.get("annotation", {}).get("extended_fields", {}).get("local_ref_id", "未知")
                        return True, ref_id
                except json.JSONDecodeError:
                    continue
    except Exception:
        pass
    
    return False, None


def generate_full_prompt(paper_title: str, citation_count: str, citation_format: str) -> str:
    """
    根据用户输入生成完整的 LLM Prompt
    """
    prompt_template = read_prompt_template()
    
    # 构建用户补充信息
    user_info = []
    if citation_count.strip():
        user_info.append(f"citation_count: {citation_count.strip()}")
    else:
        user_info.append("citation_count: null")
    
    if citation_format.strip():
        user_info.append(f'citation_format: "{citation_format.strip()}"')
    else:
        user_info.append('citation_format: null')
    
    user_info_block = "\n".join(user_info)
    
    # 将用户补充信息插入到 Prompt 中
    full_prompt = f"""{prompt_template}

---

【用户已填写的补充信息】
{user_info_block}

【论文标题】
{paper_title}

【论文全文】
（请在此处粘贴论文全文内容）
"""
    return full_prompt


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/generate_prompt", methods=["POST"])
def api_generate_prompt():
    """生成完整 Prompt"""
    data = request.get_json() or {}
    paper_title = data.get("paper_title", "")
    citation_count = data.get("citation_count", "")
    citation_format = data.get("citation_format", "")
    
    if not paper_title.strip():
        return jsonify({"success": False, "error": "论文题目不能为空"}), 400
    
    prompt = generate_full_prompt(paper_title, citation_count, citation_format)
    return jsonify({"success": True, "prompt": prompt})


def auto_fix_json(json_text: str) -> tuple[str, str]:
    """
    尝试自动修复常见 JSON 格式错误
    返回: (修复后的JSON, 修复说明)
    """
    original = json_text.strip()
    fixes = []
    
    # 尝试1: 处理多余的右大括号 } (close > open)
    open_braces = original.count('{')
    close_braces = original.count('}')
    if close_braces > open_braces:
        excess = close_braces - open_braces
        fixed = original
        for _ in range(excess):
            # 从末尾去掉多余的 }
            last_brace = fixed.rfind('}')
            if last_brace > 0:
                fixed = fixed[:last_brace] + fixed[last_brace+1:]
        try:
            json.loads(fixed)
            fixes.append(f"去除了 {excess} 个多余的 '}}'")
            return fixed, "; ".join(fixes)
        except json.JSONDecodeError:
            pass
    
    # 尝试2: 处理多余的右中括号 ] (close > open)
    open_brackets = original.count('[')
    close_brackets = original.count(']')
    if close_brackets > open_brackets:
        excess = close_brackets - open_brackets
        fixed = original
        for _ in range(excess):
            last_bracket = fixed.rfind(']')
            if last_bracket > 0:
                fixed = fixed[:last_bracket] + fixed[last_bracket+1:]
        try:
            json.loads(fixed)
            fixes.append(f"去除了 {excess} 个多余的 ']'")
            return fixed, "; ".join(fixes)
        except json.JSONDecodeError:
            pass
    
    # 尝试3: 补充缺失的右大括号 }
    if open_braces > close_braces:
        missing = open_braces - close_braces
        fixed = original + ('}' * missing)
        try:
            json.loads(fixed)
            fixes.append(f"补充了 {missing} 个缺失的 '}}'")
            return fixed, "; ".join(fixes)
        except json.JSONDecodeError:
            pass
    
    # 尝试4: 补充缺失的右中括号 ]
    if open_brackets > close_brackets:
        missing = open_brackets - close_brackets
        fixed = original + (']' * missing)
        try:
            json.loads(fixed)
            fixes.append(f"补充了 {missing} 个缺失的 ']'")
            return fixed, "; ".join(fixes)
        except json.JSONDecodeError:
            pass
    
    # 尝试5: 同时补充 } 和 ]
    if open_braces > close_braces or open_brackets > close_brackets:
        fixed = original
        if open_braces > close_braces:
            fixed += '}' * (open_braces - close_braces)
        if open_brackets > close_brackets:
            fixed += ']' * (open_brackets - close_brackets)
        try:
            json.loads(fixed)
            fixes.append("补充了缺失的括号")
            return fixed, "; ".join(fixes)
        except json.JSONDecodeError:
            pass
    
    # 尝试6: 去除末尾多余的逗号
    fixed = re.sub(r',\s*}', '}', original)
    fixed = re.sub(r',\s*]', ']', fixed)
    if fixed != original:
        try:
            json.loads(fixed)
            fixes.append("去除了末尾多余的逗号")
            return fixed, "; ".join(fixes)
        except json.JSONDecodeError:
            pass
    
    # 尝试7: 处理 Extra data（JSON 后面跟着额外文本）
    # 策略：从末尾逐个字符截断，找到第一个可解析的 JSON 前缀
    fixed = original
    for i in range(len(fixed) - 1, 0, -1):
        if fixed[i] == '}':
            candidate = fixed[:i+1]
            try:
                json.loads(candidate)
                if candidate != original:
                    fixes.append(f"截断了末尾多余内容（保留 {i+1} 字符）")
                    return candidate, "; ".join(fixes)
            except json.JSONDecodeError:
                continue
    
    # 尝试8: 修复字符串中未转义的双引号
    # 策略：扫描整个 JSON，当在字符串内部遇到双引号时，
    #       根据后面字符判断是合法结束还是内部未转义引号
    def fix_unescaped_quotes_smart(text: str) -> str:
        result = []
        in_string = False
        escaped = False
        
        i = 0
        while i < len(text):
            char = text[i]
            
            if char == '\\' and in_string and not escaped:
                escaped = True
                result.append(char)
            elif char == '"' and in_string and not escaped:
                # 检查后面是否是合法的 JSON 结构字符
                j = i + 1
                while j < len(text) and text[j] in ' \t\n\r':
                    j += 1
                
                if j < len(text) and text[j] in ':,}]':
                    # 合法字符串结束
                    in_string = False
                    result.append(char)
                else:
                    # 字符串内部的未转义引号
                    result.append('\\"')
            elif char == '"' and not in_string:
                in_string = True
                result.append(char)
            elif char == '"' and in_string and escaped:
                escaped = False
                result.append(char)
            else:
                if escaped:
                    escaped = False
                result.append(char)
            
            i += 1
        
        return ''.join(result)
    
    fixed = fix_unescaped_quotes_smart(original)
    if fixed != original:
        try:
            json.loads(fixed)
            fixes.append("修复了字符串中未转义的双引号")
            return fixed, "; ".join(fixes)
        except json.JSONDecodeError:
            pass
    
    # 尝试9: 修复无效的转义序列（如 \$ \^ 等）
    # JSON 只允许 \" \\ \/ \b \f \n \r \t \uXXXX
    fixed = re.sub(r'\\([^"\\\/bfnrtu])', r'\\\\\1', original)
    if fixed != original:
        # 修复转义后，可能还存在括号不匹配的问题，一并尝试补充
        brace_fixed = fixed
        open_braces = brace_fixed.count('{')
        close_braces = brace_fixed.count('}')
        open_brackets = brace_fixed.count('[')
        close_brackets = brace_fixed.count(']')
        if open_braces > close_braces:
            brace_fixed += '}' * (open_braces - close_braces)
        if open_brackets > close_brackets:
            brace_fixed += ']' * (open_brackets - close_brackets)
        try:
            json.loads(brace_fixed)
            fix_msgs = ["修复了无效的转义序列"]
            if brace_fixed != fixed:
                fix_msgs.append("补充了缺失的括号")
            fixes.append("; ".join(fix_msgs))
            return brace_fixed, "; ".join(fixes)
        except json.JSONDecodeError:
            # 即使括号不匹配未修复，如果转义修复本身有效，也尝试返回
            try:
                json.loads(fixed)
                fixes.append("修复了无效的转义序列")
                return fixed, "; ".join(fixes)
            except json.JSONDecodeError:
                pass
    
    # 尝试10: 修复中文引号导致的字符串结构混乱
    # 场景：LLM 在字符串值中使用中文右引号"(U+201D)，导致后续 JSON 结构字符被吞入字符串
    try:
        json.loads(original)
    except json.JSONDecodeError as e:
        err_msg = str(e).lower()
        if "expecting ','" in err_msg or "extra data" in err_msg:
            pos = e.colno - 1
            # 从错误位置向前搜索中文右引号（限制 500 字符）
            for i in range(pos, max(0, pos - 500), -1):
                if original[i] == '\u201d':  # 中文右引号
                    # 检查后面是否是 JSON 结构字符
                    j = i + 1
                    while j < len(original) and original[j] in ' \t\n\r':
                        j += 1
                    if j < len(original) and original[j] in '}],':
                        # 将中文右引号替换为英文双引号，让字符串在这里结束
                        candidate = original[:i] + '"' + original[i+1:]
                        try:
                            json.loads(candidate)
                            fixes.append("修复了中文引号导致的字符串结构错误")
                            return candidate, "; ".join(fixes)
                        except json.JSONDecodeError:
                            # 替换后可能仍有括号不匹配，尝试去掉多余的 }
                            pass
                        
                        # 准确计数并修复括号
                        def count_braces_acc(text):
                            in_str = False
                            esc = False
                            o = c = ob = cb = 0
                            for ch in text:
                                if ch == '\\' and in_str and not esc:
                                    esc = True
                                elif ch == '"' and in_str and not esc:
                                    in_str = False
                                elif ch == '"' and not in_str:
                                    in_str = True
                                elif ch == '{' and not in_str:
                                    o += 1
                                elif ch == '}' and not in_str:
                                    c += 1
                                elif ch == '[' and not in_str:
                                    ob += 1
                                elif ch == ']' and not in_str:
                                    cb += 1
                                if esc and ch != '\\':
                                    esc = False
                            return o, c, ob, cb
                        
                        o, c, ob, cb = count_braces_acc(candidate)
                        brace_fixed = candidate
                        if c > o:
                            for _ in range(c - o):
                                last = brace_fixed.rfind('}')
                                if last > 0:
                                    brace_fixed = brace_fixed[:last] + brace_fixed[last+1:]
                        elif o > c:
                            brace_fixed += '}' * (o - c)
                        if cb > ob:
                            for _ in range(cb - ob):
                                last = brace_fixed.rfind(']')
                                if last > 0:
                                    brace_fixed = brace_fixed[:last] + brace_fixed[last+1:]
                        elif ob > cb:
                            brace_fixed += ']' * (ob - cb)
                        
                        try:
                            json.loads(brace_fixed)
                            fix_msgs = ["修复了中文引号导致的字符串结构错误"]
                            if brace_fixed != candidate:
                                fix_msgs.append("调整了括号匹配")
                            fixes.append("; ".join(fix_msgs))
                            return brace_fixed, "; ".join(fixes)
                        except json.JSONDecodeError:
                            pass
                        
                        # 尝试从中文引号后的连续 } 序列末尾去掉不同数量的 }
                        # 找到连续 } 序列
                        seq_start = i + 1
                        seq_end = seq_start
                        while seq_end < len(candidate) and candidate[seq_end] == '}':
                            seq_end += 1
                        seq_len = seq_end - seq_start
                        
                        if seq_len > 0:
                            for remove in range(1, min(seq_len + 1, 10)):
                                brace_fixed = candidate[:seq_end - remove] + candidate[seq_end:]
                                try:
                                    json.loads(brace_fixed)
                                    fix_msgs = ["修复了中文引号导致的字符串结构错误"]
                                    if remove > 0:
                                        fix_msgs.append(f"去除了连续 '}}' 中的 {remove} 个")
                                    fixes.append("; ".join(fix_msgs))
                                    return brace_fixed, "; ".join(fixes)
                                except json.JSONDecodeError:
                                    pass
                        
                        break  # 只尝试最近的一个中文引号
    
    return original, "无法自动修复，请手动修改"


@app.route("/api/fix_json", methods=["POST"])
def api_fix_json():
    """自动修复 JSON 格式错误"""
    data = request.get_json() or {}
    json_text = data.get("json_text", "")
    
    if not json_text.strip():
        return jsonify({"success": False, "error": "JSON 内容不能为空"}), 400
    
    fixed_json, fix_description = auto_fix_json(json_text)
    
    # 验证修复后的 JSON
    try:
        json.loads(fixed_json)
        is_fixed = fixed_json.strip() != json_text.strip()
        return jsonify({
            "success": True,
            "fixed": is_fixed,
            "fixed_json": fixed_json,
            "description": fix_description
        })
    except json.JSONDecodeError as e:
        return jsonify({
            "success": True,
            "fixed": False,
            "fixed_json": fixed_json,
            "description": f"自动修复失败: {str(e)}"
        })


@app.route("/api/check_duplicate", methods=["POST"])
def api_check_duplicate():
    """根据论文标题检查是否已存在"""
    data = request.get_json() or {}
    paper_title = data.get("paper_title", "")
    
    if not paper_title.strip():
        return jsonify({"success": False, "error": "论文题目不能为空"}), 400
    
    is_duplicate, ref_id = check_duplicate_by_title(paper_title)
    
    return jsonify({
        "success": True,
        "duplicate": is_duplicate,
        "ref_id": ref_id,
        "title": paper_title.strip()
    })


@app.route("/api/save_draft", methods=["POST"])
def api_save_draft():
    """保存 LLM 输出的 JSON 到草稿文件（不检查格式，草稿允许存放待修复内容）"""
    data = request.get_json() or {}
    json_text = data.get("json_text", "")
    
    if not json_text.strip():
        return jsonify({"success": False, "error": "JSON 内容不能为空"}), 400
    
    try:
        with open(DRAFT_FILE, "w", encoding="utf-8") as f:
            f.write(json_text.strip() + "\n")
        return jsonify({"success": True, "message": "已保存到草稿文件"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/validate", methods=["POST"])
def api_validate():
    """调用 llm_json_validator.py 校验草稿"""
    try:
        result = subprocess.run(
            [sys.executable, str(VALIDATOR_SCRIPT), "--input", str(DRAFT_FILE), "--line", "1"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=str(PROJECT_ROOT)
        )
        
        is_valid = result.returncode == 0
        output = result.stdout + result.stderr
        
        return jsonify({
            "success": True,
            "valid": is_valid,
            "output": output
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/commit", methods=["POST"])
def api_commit():
    """调用 --commit 入库"""
    try:
        result = subprocess.run(
            [sys.executable, str(VALIDATOR_SCRIPT), "--input", str(DRAFT_FILE), "--line", "1", "--commit"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=str(PROJECT_ROOT)
        )
        
        output = result.stdout + result.stderr
        is_success = "已追加到" in output and "已清空草稿" in output
        is_duplicate = "重复检测到" in output
        
        return jsonify({
            "success": True,
            "committed": is_success,
            "duplicate": is_duplicate,
            "output": output
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/draft_status", methods=["GET"])
def api_draft_status():
    """获取草稿文件状态"""
    try:
        if not DRAFT_FILE.exists():
            return jsonify({"exists": False, "line_count": 0, "content": ""})
        
        with open(DRAFT_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        line_count = len([l for l in lines if l.strip()])
        first_line = lines[0].strip() if lines else ""
        
        # 尝试提取标题
        title = ""
        if first_line:
            # 方法1: 正常JSON解析
            try:
                data = json.loads(first_line)
                for item in data.get("data_content", []):
                    if item.get("content_role") == "title":
                        title = item.get("content", "")
                        break
                if not title:
                    title = data.get("annotation", {}).get("extended_fields", {}).get("title", "")
            except:
                pass
            
            # 方法2: JSON解析失败时，用正则表达式提取标题
            if not title:
                # 匹配 "content_role":"title" 后面的 "content":"标题内容"
                match = re.search(r'"content_role"\s*:\s*"title".*?"content"\s*:\s*"([^"]+)"', first_line)
                if match:
                    title = match.group(1)
                else:
                    # 备选：匹配 "title":"标题内容"
                    match = re.search(r'"title"\s*:\s*"([^"]+)"', first_line)
                    if match:
                        title = match.group(1)
        
        return jsonify({
            "exists": True,
            "line_count": line_count,
            "title": title,
            "preview": first_line[:200] + "..." if len(first_line) > 200 else first_line
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/list_papers", methods=["GET"])
def api_list_papers():
    """列出已入库的论文"""
    papers = []
    try:
        if DATA_FILE.exists():
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                for idx, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        data = json.loads(line)
                        extended = data.get("annotation", {}).get("extended_fields", {})
                        meta = extended.get("domain_specific", {}).get("module_01_metadata", {})
                        
                        title = ""
                        for item in data.get("data_content", []):
                            if item.get("content_role") == "title":
                                title = item.get("content", "")
                                break
                        if not title:
                            title = extended.get("title", "未知标题")
                        
                        # 提取时间：优先用 process_metadata.record_created_at，不存在则回退到 last_modified_time
                        created_at = data.get("process_metadata", {}).get("record_created_at", "")
                        if not created_at:
                            created_at = data.get("last_modified_time", "")
                        
                        papers.append({
                            "index": idx,
                            "local_ref_id": meta.get("local_ref_id", "未知"),
                            "title": title,
                            "doi": data.get("identifier", {}).get("value", ""),
                            "citation_count": meta.get("citation_count"),
                            "created_at": created_at
                        })
                    except json.JSONDecodeError:
                        continue
        
        return jsonify({"success": True, "papers": papers, "total": len(papers)})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/clear_draft", methods=["POST"])
def api_clear_draft():
    """清空草稿文件"""
    try:
        with open(DRAFT_FILE, "w", encoding="utf-8") as f:
            pass
        return jsonify({"success": True, "message": "草稿已清空"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


if __name__ == "__main__":
    print("=" * 60)
    print("论文数据提取 Web 界面")
    print("=" * 60)
    print(f"项目目录: {PROJECT_ROOT}")
    print(f"数据文件: {DATA_FILE}")
    print(f"草稿文件: {DRAFT_FILE}")
    print("-" * 60)
    print("请用浏览器访问: http://localhost:5000")
    print("按 Ctrl+C 停止服务")
    print("=" * 60)
    app.run(host="0.0.0.0", port=5000, debug=False)
