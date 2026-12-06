# -*- coding: utf-8 -*-
r"""
DOCFINDER HELPER: search_transcripts.py
Công cụ tìm kiếm và bóc tách dữ liệu lịch sử các cuộc trò chuyện (Transcripts) trong Antigravity.
Định dạng nguồn: <appDataDir>\brain\<conversation-id>\.system_generated\logs\transcript.jsonl
"""

import os
import sys
import json
import re
import argparse
from datetime import datetime

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

DEFAULT_BRAIN_DIR = os.path.expanduser(r"~\.gemini\antigravity\brain")

def get_brain_dir(custom_path=None):
    if custom_path and os.path.isdir(custom_path):
        return os.path.abspath(custom_path)
    if os.path.isdir(DEFAULT_BRAIN_DIR):
        return os.path.abspath(DEFAULT_BRAIN_DIR)
    # Thử tìm kiếm trên ổ C
    fallback = r"C:\Users\PC\.gemini\antigravity\brain"
    if os.path.isdir(fallback):
        return fallback
    raise FileNotFoundError(f"Không tìm thấy thư mục brain của Antigravity tại {DEFAULT_BRAIN_DIR}")

def list_recent_conversations(brain_dir, limit=10):
    """Liệt kê các cuộc trò chuyện gần nhất theo thời gian sửa đổi."""
    entries = []
    for d in os.listdir(brain_dir):
        conv_path = os.path.join(brain_dir, d)
        if not os.path.isdir(conv_path):
            continue
        compact_file = os.path.join(conv_path, ".system_generated", "logs", "transcript.jsonl")
        if os.path.isfile(compact_file):
            mtime = os.path.getmtime(compact_file)
            entries.append((d, mtime, compact_file))
        else:
            mtime = os.path.getmtime(conv_path)
            entries.append((d, mtime, None))

    entries.sort(key=lambda x: x[1], reverse=True)
    top_entries = entries[:limit]

    print(f"\n{'='*90}")
    print(f"DANH SÁCH {len(top_entries)} CUỘC TRÒ CHUYỆN GẦN NHẤT TRONG ANTIGRAVITY")
    print(f"{'='*90}")

    for idx, (conv_id, mtime, compact_file) in enumerate(top_entries, 1):
        dt_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")
        first_prompt = "N/A"
        step_count = 0
        if compact_file and os.path.isfile(compact_file):
            try:
                with open(compact_file, 'r', encoding='utf-8', errors='ignore') as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        step_count += 1
                        if first_prompt == "N/A":
                            data = json.loads(line)
                            if data.get("type") == "USER_INPUT":
                                first_prompt = data.get("content", "").strip().replace("\n", " ")[:80]
            except Exception:
                pass
        
        print(f"[{idx:02d}] ID: {conv_id}")
        print(f"     Thời gian: {dt_str} | Số bước: {step_count}")
        print(f"     Yêu cầu đầu: {first_prompt}...")
        print(f"     Liên kết: conversation://{conv_id}")
        print("-" * 90)

def search_query_in_transcripts(brain_dir, query, role=None, max_results=10):
    """Tìm kiếm từ khóa trên tất cả các tệp transcript.jsonl."""
    pattern = re.compile(re.escape(query), re.IGNORECASE)
    matches = []
    
    conv_dirs = [os.path.join(brain_dir, d) for d in os.listdir(brain_dir) if os.path.isdir(os.path.join(brain_dir, d))]
    # Sắp xếp thư mục mới nhất lên đầu
    conv_dirs.sort(key=lambda p: os.path.getmtime(p), reverse=True)

    print(f"[*] Đang quét từ khóa '{query}' trên {len(conv_dirs)} cuộc trò chuyện...")

    for conv_path in conv_dirs:
        conv_id = os.path.basename(conv_path)
        log_file = os.path.join(conv_path, ".system_generated", "logs", "transcript.jsonl")
        if not os.path.isfile(log_file):
            continue

        try:
            with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    step = json.loads(line)
                    step_type = step.get("type", "")
                    if role and step_type != role:
                        continue

                    content = step.get("content", "") or ""
                    thinking = step.get("thinking", "") or ""
                    tool_calls_str = json.dumps(step.get("tool_calls", []))

                    hit = False
                    match_snippet = ""

                    if pattern.search(content):
                        hit = True
                        m = pattern.search(content)
                        start = max(0, m.start() - 60)
                        end = min(len(content), m.end() + 100)
                        match_snippet = content[start:end].replace("\n", " ")
                    elif pattern.search(thinking):
                        hit = True
                        m = pattern.search(thinking)
                        start = max(0, m.start() - 60)
                        end = min(len(thinking), m.end() + 100)
                        match_snippet = f"[Thinking] {thinking[start:end].replace('\n', ' ')}"
                    elif pattern.search(tool_calls_str):
                        hit = True
                        m = pattern.search(tool_calls_str)
                        start = max(0, m.start() - 40)
                        end = min(len(tool_calls_str), m.end() + 80)
                        match_snippet = f"[Tool Call] {tool_calls_str[start:end]}"

                    if hit:
                        matches.append({
                            "conv_id": conv_id,
                            "step_index": step.get("step_index", -1),
                            "type": step_type,
                            "created_at": step.get("created_at", ""),
                            "snippet": match_snippet,
                            "log_file": log_file
                        })
                        if len(matches) >= max_results:
                            break
        except Exception:
            continue

        if len(matches) >= max_results:
            break

    print(f"\n{'='*90}")
    print(f"KẾT QUẢ TÌM KIẾM CHO: '{query}' (Tìm thấy {len(matches)} vị trí)")
    print(f"{'='*90}")

    for idx, m in enumerate(matches, 1):
        print(f"[{idx:02d}] Cuộc trò chuyện: conversation://{m['conv_id']}")
        print(f"     Bước: #{m['step_index']} | Loại: {m['type']} | Thời gian: {m['created_at']}")
        print(f"     Ngữ cảnh: ...{m['snippet']}...")
        print("-" * 90)

def inspect_conversation(brain_dir, conv_id, summary_only=False, step_target=None, fetch_full=False):
    """Bóc tách chi tiết một cuộc trò chuyện bằng conversation ID."""
    conv_path = os.path.join(brain_dir, conv_id)
    if not os.path.isdir(conv_path):
        print(f"[!] Không tìm thấy thư mục cho conversation ID: {conv_id}")
        return

    log_dir = os.path.join(conv_path, ".system_generated", "logs")
    compact_file = os.path.join(log_dir, "transcript.jsonl")
    full_file = os.path.join(log_dir, "transcript_full.jsonl")

    if not os.path.isfile(compact_file):
        print(f"[!] Không tìm thấy tệp transcript.jsonl tại: {compact_file}")
        return

    steps = []
    with open(compact_file, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            line = line.strip()
            if line:
                steps.append(json.loads(line))

    if summary_only:
        print(f"\n{'='*90}")
        print(f"TÓM TẮT CUỘC TRÒ CHUYỆN: conversation://{conv_id}")
        print(f"{'='*90}")
        print(f"Tổng số bước (Steps): {len(steps)}")
        if steps:
            print(f"Bắt đầu: {steps[0].get('created_at', 'N/A')}")
            print(f"Kết thúc: {steps[-1].get('created_at', 'N/A')}")
        
        user_prompts = [s for s in steps if s.get("type") == "USER_INPUT"]
        print(f"\nDanh sách {len(user_prompts)} yêu cầu từ Người dùng:")
        for idx, u in enumerate(user_prompts, 1):
            text = u.get("content", "").strip().replace("\n", " ")[:120]
            print(f"  {idx}. [Bước #{u.get('step_index')}] {text}...")
        return

    if step_target is not None:
        target_step = None
        for s in steps:
            if s.get("step_index") == step_target:
                target_step = s
                break
        if not target_step:
            print(f"[!] Không tìm thấy bước #{step_target}")
            return

        if fetch_full and os.path.isfile(full_file):
            try:
                with open(full_file, 'r', encoding='utf-8', errors='ignore') as f_full:
                    for line in f_full:
                        line = line.strip()
                        if line:
                            s_full = json.loads(line)
                            if s_full.get("step_index") == step_target:
                                target_step = s_full
                                break
            except Exception as e:
                print(f"[!] Lỗi khi đọc transcript_full.jsonl: {e}")

        print(f"\n{'='*90}")
        print(f"CHI TIẾT BƯỚC #{step_target} TRONG CUỘC TRÒ CHUYỆN conversation://{conv_id}")
        print(f"{'='*90}")
        print(f"Loại: {target_step.get('type')} | Nguồn: {target_step.get('source')}")
        print(f"Thời gian: {target_step.get('created_at')}")
        print(f"Truncated fields: {target_step.get('truncated_fields', [])}")
        print("\n--- CONTENT ---")
        print(target_step.get("content", ""))
        if target_step.get("tool_calls"):
            print("\n--- TOOL CALLS ---")
            print(json.dumps(target_step.get("tool_calls"), indent=2, ensure_ascii=False))
        return

    print(f"[*] Sử dụng --summary hoặc --step <index> để xem chi tiết cuộc trò chuyện.")

def main():
    parser = argparse.ArgumentParser(description="DocFinder - Công cụ tra cứu lịch sử cuộc trò chuyện Antigravity")
    parser.add_argument("-q", "--query", help="Từ khóa tìm kiếm trên toàn bộ các transcript")
    parser.add_argument("-c", "--conv-id", help="Conversation ID cần phân tích chi tiết")
    parser.add_argument("-s", "--summary", action="store_true", help="Hiển thị tóm tắt cuộc trò chuyện")
    parser.add_argument("--step", type=int, help="Xem chi tiết một bước cụ thể theo step_index")
    parser.add_argument("--full", action="store_true", help="Đọc từ transcript_full.jsonl nếu có trường bị rút gọn")
    parser.add_argument("--role", choices=["USER_INPUT", "PLANNER_RESPONSE"], help="Lọc bước theo vai trò")
    parser.add_argument("-l", "--list-recent", type=int, default=0, help="Liệt kê N cuộc trò chuyện gần nhất")
    parser.add_argument("-m", "--max-results", type=int, default=10, help="Số lượng kết quả tìm kiếm tối đa")
    parser.add_argument("--brain-dir", help="Đường dẫn tùy biến tới thư mục brain của Antigravity")

    args = parser.parse_args()

    try:
        brain_dir = get_brain_dir(args.brain_dir)
    except Exception as e:
        print(f"[!] Lỗi khởi tạo: {e}")
        sys.exit(1)

    if args.list_recent > 0:
        list_recent_conversations(brain_dir, limit=args.list_recent)
    elif args.conv_id:
        inspect_conversation(brain_dir, args.conv_id, summary_only=args.summary, step_target=args.step, fetch_full=args.full)
    elif args.query:
        search_query_in_transcripts(brain_dir, args.query, role=args.role, max_results=args.max_results)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
