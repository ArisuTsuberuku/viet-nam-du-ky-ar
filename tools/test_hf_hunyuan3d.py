#!/usr/bin/env python3
"""
Thử nghiệm tách nền (rembg) và gọi Hugging Face Space miễn phí (tencent/Hunyuan3D-2 / 2.1)
cho tượng Phật Bà Quan Âm Sơn Trà (da_nang_l2).
Nếu Space trả về file .glb trong giới hạn timeout, lưu vào art/raw_3d/da_nang_l2_statue_raw.glb.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

import requests
from PIL import Image
from rembg import remove

REPO_ROOT = Path(__file__).resolve().parent.parent
REF_IMG = REPO_ROOT / "art" / "references" / "landmarks" / "da_nang_l2" / "ref_01.jpg"
CLEAN_IMG = REPO_ROOT / "art" / "references" / "landmarks" / "da_nang_l2" / "input_clean.png"
RAW_OUT = REPO_ROOT / "art" / "raw_3d" / "da_nang_l2_statue_raw.glb"


def prepare_clean_image():
    RAW_OUT.parent.mkdir(parents=True, exist_ok=True)
    img = Image.open(REF_IMG).convert("RGBA")
    # Cắt nhẹ bỏ chữ ngày chụp góc trái dưới, giữ trọn đỉnh vương miện và đài sen
    w, h = img.size
    crop = img.crop((int(w * 0.14), int(h * 0.02), int(w * 0.86), int(h * 0.85)))
    crop.thumbnail((768, 768), Image.Resampling.LANCZOS)
    fg = remove(crop)
    bg = Image.new("RGBA", fg.size, (245, 245, 245, 255))
    bg.alpha_composite(fg)
    bg.convert("RGB").save(CLEAN_IMG, format="PNG")
    print(f"[rembg] Đã tạo ảnh tách nền sạch -> {CLEAN_IMG} ({bg.size})")


def try_hunyuan_space(space_host: str, timeout_sec: int = 120) -> bool:
    print(f"[Hunyuan3D] Đang thử gọi {space_host}...")
    try:
        # 1. Inspect /gradio_api/info hoặc /info
        info_url = f"{space_host}/gradio_api/info"
        ir = requests.get(info_url, timeout=15)
        if ir.status_code != 200:
            info_url = f"{space_host}/info"
            ir = requests.get(info_url, timeout=15)
        if ir.status_code != 200:
            print(f"[Hunyuan3D] {space_host} /info HTTP {ir.status_code}")
            return False
        info = ir.json()
        named = info.get("named_endpoints") or {}
        # Tìm endpoint shape/generation
        ep_name = None
        for k in ["/shape_generation", "/generation_all", "/gen_shape", "/predict"]:
            if k in named:
                ep_name = k
                break
        if not ep_name and named:
            ep_name = next(iter(named.keys()))
        print(f"[Hunyuan3D] Endpoints: {list(named.keys())[:6]} -> chọn {ep_name}")

        # 2. Upload ảnh lên Gradio (thử cả /upload và /gradio_api/upload)
        api_prefix = "/gradio_api" if info_url.endswith("/gradio_api/info") else ""
        ur = None
        for up_ep in [f"{api_prefix}/upload", "/upload", "/gradio_api/upload"]:
            with open(CLEAN_IMG, "rb") as f:
                cand_ur = requests.post(f"{space_host}{up_ep}", files={"files": (CLEAN_IMG.name, f, "image/png")}, timeout=30)
            if cand_ur.status_code == 200:
                ur = cand_ur
                api_prefix = "/gradio_api" if up_ep.startswith("/gradio_api") else ""
                break
        if ur is None or ur.status_code != 200:
            print(f"[Hunyuan3D] upload lỗi")
            return False
        uploaded_path = ur.json()[0]
        print(f"[Hunyuan3D] Đã upload ({api_prefix or '/'}): {uploaded_path}")

        ep_spec = named.get(ep_name, {})
        params = ep_spec.get("parameters") or []
        payload_data = []
        for p in params:
            label = (p.get("label") or p.get("parameter_name") or "").lower()
            ptype = (p.get("type") or {}).get("type") or ""
            if "image" in label or ptype == "blob" or p.get("component") == "Image":
                payload_data.append({"path": uploaded_path, "meta": {"_type": "gradio.FileData"}})
            elif "parameter_default" in p:
                payload_data.append(p["parameter_default"])
            else:
                payload_data.append(None)

        call_url = f"{space_host}{api_prefix}/call{ep_name}"
        cr = requests.post(call_url, json={"data": payload_data}, timeout=20)
        if cr.status_code != 200 and api_prefix == "":
            call_url = f"{space_host}/gradio_api/call{ep_name}"
            cr = requests.post(call_url, json={"data": payload_data}, timeout=20)
        if cr.status_code != 200:
            print(f"[Hunyuan3D] call HTTP {cr.status_code}: {cr.text[:200]}")
            return False
        event_id = cr.json().get("event_id")
        if not event_id:
            print(f"[Hunyuan3D] Không có event_id: {cr.text[:200]}")
            return False

        sse_url = f"{call_url}/{event_id}"
        t0 = time.time()
        with requests.get(sse_url, stream=True, timeout=timeout_sec) as sr:
            cur_event = ""
            for raw_line in sr.iter_lines(decode_unicode=True):
                if time.time() - t0 > timeout_sec:
                    print("[Hunyuan3D] Quá thời gian chờ GPU.")
                    return False
                if not raw_line:
                    continue
                if raw_line.startswith("event:"):
                    cur_event = raw_line.split(":", 1)[1].strip()
                elif raw_line.startswith("data:"):
                    data_str = raw_line.split(":", 1)[1].strip()
                    if cur_event == "error":
                        print(f"[Hunyuan3D] Lỗi từ Space: {data_str[:300]}")
                        return False
                    if cur_event == "complete":
                        glb_url = None
                        for hit in re.findall(r'"url"\s*:\s*"([^"]+\.glb[^"]*)"', data_str):
                            glb_url = hit
                            break
                        if not glb_url:
                            for hit in re.findall(r'"path"\s*:\s*"([^"]+\.glb)"', data_str):
                                glb_url = f"{space_host}{api_prefix}/file={hit}"
                                break
                        if glb_url:
                            gr = requests.get(glb_url, timeout=40)
                            if gr.status_code == 200 and len(gr.content) > 5000:
                                RAW_OUT.write_bytes(gr.content)
                                print(f"[Hunyuan3D] Tải thành công {RAW_OUT} ({len(gr.content)/1024:.1f} KB)")
                                return True
                        return False
    except Exception as exc:
        print(f"[Hunyuan3D] Ngoại lệ với {space_host}: {exc}")
    return False


def main():
    prepare_clean_image()
    for host in [
        "https://tencent-hunyuan3d-2.hf.space",
        "https://tencent-hunyuan3d-2-1.hf.space",
    ]:
        if try_hunyuan_space(host, timeout_sec=110):
            return
    print("[Hunyuan3D] Space công khai đang giới hạn/bận -> Dùng phương án tượng điêu khắc trực tiếp trong Blender.")


if __name__ == "__main__":
    main()
