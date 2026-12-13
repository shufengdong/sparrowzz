"""独立 OpenDSS 验收与来源身份辅助；不包含运行客户端或模型生成器。"""

import hashlib
from pathlib import Path
import sys


def load_dss():
    try:
        import opendssdirect
    except ModuleNotFoundError:
        available = Path("/tmp/ieee123-oracle-deps")
        if available.is_dir():
            sys.path.insert(0, str(available))
        import opendssdirect
    return opendssdirect


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
