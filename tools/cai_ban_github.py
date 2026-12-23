"""Cài bản mới nhất trên GitHub vào thư mục dự án (bản sao lưu trong OneDrive).

Cách dùng (chạy ở bất kì đâu, đường dẫn có dấu & cũng được):
    python tools/cai_ban_github.py --kho D:\\Dev\\viet-nam-du-ky-ar --dich "<thư mục dự án>"

Việc làm:
  1. git pull ở --kho.
  2. So thư mục đích với bản đã cài lần trước (archive/ban-cai-github.json). Tệp nào người dùng
     đã sửa riêng thì DỪNG và liệt kê, không ghi đè. Thêm --ghi-de để vẫn cài (bản riêng vào archive/).
  3. Chép tệp mới, bản cũ cất vào archive/<ngày-giờ>-truoc-khi-cai/. Không đụng .gitignore, .env,
     archive/ và những tệp không có trên GitHub.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
SKIP = {".gitignore"}


def norm(b):
    return hashlib.md5(b if b"\0" in b[:8000] else b.replace(b"\r", b"")).hexdigest()


def read(p):
    with open(p, "rb") as f:
        return f.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kho", required=True)
    ap.add_argument("--dich", required=True)
    ap.add_argument("--ghi-de", action="store_true")
    ap.add_argument("--khong-pull", action="store_true")
    a = ap.parse_args()

    def git(*c, check=True):
        return subprocess.run(["git", "-C", a.kho, "-c", "core.quotepath=false", *c], capture_output=True, check=check).stdout

    if not a.khong_pull:
        git("pull", "--ff-only")
    new = git("rev-parse", "HEAD").decode().strip()
    files = [f for f in git("ls-files").decode().splitlines() if f not in SKIP]
    state = os.path.join(a.dich, "archive", "ban-cai-github.json")
    old = json.load(open(state, encoding="utf-8"))["commit"] if os.path.exists(state) else None
    old_files = set(git("ls-tree", "-r", "--name-only", old).decode().splitlines()) - SKIP if old else set()

    todo, mine = [], []
    for f in files:
        d = os.path.join(a.dich, f)
        if not os.path.exists(d):
            todo.append(f)
            continue
        cur = norm(read(d))
        if cur == norm(read(os.path.join(a.kho, f))):
            continue
        todo.append(f)
        if old is None or (f in old_files and cur != norm(git("show", f"{old}:{f}"))) or (old and f not in old_files):
            mine.append(f)
    gone = [f for f in old_files - set(files) if os.path.exists(os.path.join(a.dich, f))]
    print(f"bản {new[:7]}: {len(todo)} tệp cần chép, {len(gone)} tệp bỏ, {len(mine)} tệp khác bản cài trước")
    if mine and not a.ghi_de:
        print("DỪNG, các tệp này đã được sửa riêng:", *mine[:40], sep="\n  ")
        return 2
    bak = os.path.join(a.dich, "archive", time.strftime("%Y-%m-%d-%Hh%M") + "-truoc-khi-cai")
    for f in todo + gone:
        d = os.path.join(a.dich, f)
        if os.path.exists(d):
            b = os.path.join(bak, f)
            os.makedirs(os.path.dirname(b), exist_ok=True)
            (shutil.move if f in gone else shutil.copy2)(d, b)
        if f not in gone:
            os.makedirs(os.path.dirname(d) or ".", exist_ok=True)
            shutil.copyfile(os.path.join(a.kho, f), d)
    ok = sum(norm(read(os.path.join(a.dich, f))) == norm(read(os.path.join(a.kho, f))) for f in files)
    os.makedirs(os.path.dirname(state), exist_ok=True)
    with open(state, "w", encoding="utf-8") as fh:
        json.dump({"commit": new, "luc": time.strftime("%Y-%m-%d %H:%M"), "may": os.environ.get("COMPUTERNAME", "")}, fh)
    print(f"khớp {ok}/{len(files)}; bản cũ ở {bak if todo else '(không có)'}")
    return 0 if ok == len(files) else 1


if __name__ == "__main__":
    sys.exit(main())
