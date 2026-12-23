"""Đường dẫn dùng chung. Tệp trung gian (khối chi tiết ~360 MB) nằm ngoài repo; đổi chỗ bằng biến môi trường STATUE_WORK."""
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
REPO = HERE.parents[2]
WORK = Path(os.environ.get("STATUE_WORK", Path(tempfile.gettempdir()) / "vndk_statue_work"))
HI = WORK / "hi"
OUT = WORK / "statues"
for d in (HI, OUT):
    d.mkdir(parents=True, exist_ok=True)
