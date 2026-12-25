"""Built-in, offline calculations. Never import science code from submissions."""
import json
from importlib import import_module
from pathlib import Path

NAMES = {
    "units": ("单位换算与量纲", "Units and dimensions"),
    "classification": ("分类指标与矩阵重建", "Classification and matrix reconstruction"),
    "tables": ("表格算术与舍入", "Table arithmetic and rounding"),
    "scale": ("共同尺度与区间交集", "Common scale and interval intersection"),
    "mechanics": ("环域平均与梁柔度", "Annular averages and beam compliance"),
    "thermal": ("热电平衡与钻孔热响应", "Thermoelectric balance and borehole thermal response"),
    "wave": ("Caputo 分数阶导数的记忆截断误差", "Memory truncation in the Caputo fractional derivative"),
    "oscillator": ("受迫振动测量与水平剪切波截止频率", "Driven oscillations and shear-horizontal plate modes"),
}


def _unique(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError("duplicate JSON key")
    return obj


def _invalid(token):
    raise ValueError("Use quoted decimal strings for non-integer values")


def read_input(path):
    with Path(path).open("rb") as f:
        raw = f.read(65537)
    if len(raw) > 65536:
        raise ValueError("Input exceeds 64 KiB")
    try:
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique,
                          parse_float=_invalid, parse_constant=_invalid)
    except RecursionError as exc:
        raise ValueError("JSON nesting too deep") from exc
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")
    return data


def calculate(name, path=None):
    if name not in NAMES:
        raise ValueError("Unknown method")
    module = import_module("." + name, __name__)
    data = read_input(path) if path is not None else module.EXAMPLE
    return {"method": name, "input": data, "result": module.run(data)}
