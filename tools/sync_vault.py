#!/usr/bin/env python3
"""Đồng bộ liên tục tài liệu dự án Việt Nam Du Ký AR sang Obsidian Vault.

Repo là nguồn sự thật (Single Source of Truth); Vault lưu bản sao chuẩn hóa để tra cứu liên máy.
Script thực hiện:
  - Đọc cấu hình ánh xạ trong tools/vault_map.json,
  - Gắn YAML frontmatter chuẩn của Vault (title, aliases, tags, type, status, created, updated, source_paths, related),
  - Tự động chuyển liên kết tương đối giữa các file trong repo thành [[wikilink]] chuẩn Obsidian,
  - Chỉ ghi đè khi nội dung thực sự thay đổi (bảo toàn ngày created/updated khi không đổi),
  - Tuyệt đối không xóa, không đổi tên bất kỳ ghi chú nào khác trong Vault.

Cách chạy (từ thư mục gốc Viet_Nam_Du_Ky_AR):
    python tools/sync_vault.py            # Đồng bộ sang Obsidian Vault
    python tools/sync_vault.py --check    # Kiểm tra độ khớp (mã thoát 0 nếu khớp 100%)
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import quote

TOOL_DIR = Path(__file__).resolve().parent
REPO = TOOL_DIR.parent
MAP_FILE = TOOL_DIR / "vault_map.json"
DEFAULT_VAULT = Path("D:/OneDrive/Documents/Obsidian Vault")
LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)\)")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")


def to_file_uri(path: Path) -> str:
    return "file:///" + quote(path.resolve().as_posix(), safe="/:")


def find_vault(cli_value: str | None) -> Path:
    if cli_value:
        return Path(cli_value)
    for env_name in ("VAULT_DIR", "OBSIDIAN_VAULT"):
        if os.environ.get(env_name):
            return Path(os.environ[env_name])
    return DEFAULT_VAULT


def convert_links(text: str, src: Path, notes_by_src: dict[str, str]) -> str:
    """Chuyển liên kết tương đối sang [[wikilink]] nếu nằm trong vault_map, ngược lại sang file:///."""
    repo_root = REPO.resolve()

    def repl_factory(in_table: bool):
        def repl(m: re.Match) -> str:
            bang, label, target = m.group(1), m.group(2), m.group(3)
            if re.match(r"^(https?:|mailto:|file:|#)", target):
                return m.group(0)
            parts = target.split("#", 1)
            rel_target = parts[0]
            frag = f"#{parts[1]}" if len(parts) > 1 and parts[1] else ""
            if not rel_target:
                return m.group(0)
            try:
                resolved = (src.parent / rel_target).resolve()
                rel_repo = resolved.relative_to(repo_root)
            except ValueError:
                return m.group(0)
            key = rel_repo.as_posix()
            if not bang and key in notes_by_src:
                sep = "\\|" if in_table else "|"
                clean_label = label.strip("`")
                return f"[[{notes_by_src[key]}{frag}{sep}{clean_label}]]"
            if resolved.exists():
                return f"{bang}[{label}]({to_file_uri(resolved)}{frag})"
            return f"{label} (`{key}` trong repo)"

        return repl

    out, in_fence = [], False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        if in_fence:
            out.append(line)
            continue
        out.append(LINK_RE.sub(repl_factory(line.lstrip().startswith("|")), line))
    return "\n".join(out)


def yaml_list(items: list[str], quote_items: bool) -> str:
    if quote_items:
        return "[" + ", ".join(json.dumps(i, ensure_ascii=False) for i in items) + "]"
    return "[" + ", ".join(items) + "]"


def build_note(
    entry: dict,
    cfg: dict,
    notes_by_src: dict[str, str],
    created: str,
    updated: str,
) -> str:
    src = REPO / entry["src"]
    body = convert_links(read_text(src).strip("\n"), src, notes_by_src)
    related = list(dict.fromkeys(entry.get("related", []) + cfg.get("common_related", [])))
    related = [r for r in related if r != entry["note"]]
    front = [
        "---",
        f"title: {json.dumps(entry['title'], ensure_ascii=False)}",
    ]
    if entry.get("aliases"):
        front.append(f"aliases: {yaml_list(entry['aliases'], quote_items=True)}")
    front.extend([
        f"tags: {yaml_list(entry['tags'], quote_items=False)}",
        f"type: {entry.get('type', 'project')}",
    ])
    if entry.get("status"):
        front.append(f"status: {entry['status']}")
    front.extend([
        f"created: {created}",
        f"updated: {updated}",
        f"source_paths: {yaml_list([str(src)], quote_items=True)}",
        f"related: {yaml_list([f'[[{r}]]' for r in related], quote_items=True)}",
        "---",
    ])
    label = cfg.get("project_label", REPO.name)
    tool_rel = TOOL_DIR.relative_to(REPO).as_posix()
    notice = [
        f"> [!NOTE] Báo cáo & Tài liệu đồng bộ liên tục từ repo {label}",
        f"> Sinh tự động từ `{entry['src']}` bằng `{tool_rel}/sync_vault.py` · [Mở file gốc trong repo]({to_file_uri(src)}).",
        f"> **Không sửa trực tiếp tại đây**; cập nhật file gốc trong repo rồi chạy `python {tool_rel}/sync_vault.py`.",
    ]
    footer = ["---", "**Liên kết trong Bộ não (MOC & Dự án):**"] + [f"- [[{r}]]" for r in related]
    return "\n".join(front + notice + ["", body, ""] + footer) + "\n"


def without_updated(text: str) -> str:
    return re.sub(r"^updated: .*$", "updated: -", text, count=1, flags=re.M)


def existing_field(text: str, field: str) -> str | None:
    m = re.search(rf"^{field}: (\S+)\s*$", text, flags=re.M)
    return m.group(1) if m else None


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Đồng bộ tài liệu Việt Nam Du Ký AR sang Obsidian Vault.")
    ap.add_argument("--check", action="store_true", help="Chỉ kiểm tra độ khớp, không ghi file")
    ap.add_argument("--vault", help="Đường dẫn thư mục gốc Obsidian Vault")
    args = ap.parse_args()

    cfg = json.loads(read_text(MAP_FILE))
    vault = find_vault(args.vault)
    if not vault.is_dir() or not ((vault / ".obsidian").exists() or (vault / "AGENTS.md").exists()):
        print(f"DỪNG: '{vault}' không phải Obsidian Vault hợp lệ.")
        return 2
    out_dir = vault / cfg["subdir"]
    notes_by_src = {n["src"]: n["note"] for n in cfg["notes"]}
    today = dt.date.today().isoformat()

    missing_src = [n["src"] for n in cfg["notes"] if not (REPO / n["src"]).exists()]
    if missing_src:
        print("DỪNG: thiếu file nguồn trong repo: " + ", ".join(missing_src))
        return 2

    changed = 0
    for entry in cfg["notes"]:
        target = out_dir / f"{entry['note']}.md"
        old = read_text(target) if target.exists() else None
        created = (existing_field(old, "created") if old else None) or today
        old_updated = (existing_field(old, "updated") if old else None) or today
        candidate = build_note(entry, cfg, notes_by_src, created, old_updated)
        if old is not None and without_updated(old) == without_updated(candidate):
            print(f"  khớp      {entry['note']}")
            continue
        changed += 1
        if args.check:
            print(f"  LỆCH      {entry['note']}  ({'chưa có' if old is None else 'nội dung khác'})")
            continue
        out_dir.mkdir(parents=True, exist_ok=True)
        new_text = build_note(entry, cfg, notes_by_src, created, today)
        target.write_text(new_text, encoding="utf-8", newline="\n")
        print(f"  {'tạo mới ' if old is None else 'cập nhật'}  {entry['note']}")

    total = len(cfg["notes"])
    if args.check:
        print(f"Kiểm tra: {total - changed}/{total} ghi chú khớp 100% với repo.")
        return 1 if changed else 0
    print(f"Hoàn tất đồng bộ: {changed} ghi chú được ghi, {total - changed} giữ nguyên -> {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
