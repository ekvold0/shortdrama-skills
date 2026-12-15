# -*- coding: utf-8 -*-
"""回归夹具：由 example_kwdata.json 克隆出长组模式（V2.16）样例。

- 第 1 组：happywan，group_mode=long，30 秒，8 镜 × 3.75 秒
- 第 2 组：2.5 flash，group_mode=long，24 秒，6 镜 × 4 秒
仅为验证长组模式的 build + verify 端到端（Excel「组模式」列、CT39、时间轴、提示词标记），
不含真实剧情，不要当交付样本。
"""
import os
import sys
import json
import copy

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
EX = os.path.join(os.path.dirname(HERE), "examples")
src = json.load(open(os.path.join(EX, "example_kwdata.json"), encoding="utf-8"))

base = copy.deepcopy(src["groups"][0])
base["params"]["camera"] = base["params"]["camera"].replace(
    "竖屏9:16（1080×1920）", "横屏4:3（1920×1440）")
base["params"]["blocking"] = base["params"]["blocking"].replace(
    "竖屏中心安全区", "横屏画面左右均衡")
gid = base["no"].split("【")[0]


def _long_group(no, model, durs, group_mode="long", tag=""):
    g = copy.deepcopy(base)
    g["no"] = no
    g["model"] = model
    g["tier"] = model
    g["group_mode"] = group_mode
    g["duration"] = round(sum(durs), 2)
    shots = []
    t0 = 0.0
    for k, d in enumerate(durs):
        s = copy.deepcopy(base["shots"][k % len(base["shots"])])
        s["id"] = "%03d" % (k + 1)
        s["dur"] = d
        s["dialogue"] = "王桂兰（中高音，语速约每秒2.5字）：我说，小伙子，让个座，我站不住了。" if k == 0 else ""
        shots.append(s)
    g["shots"] = shots
    # 提示词：按新时间轴重写镜号标记
    lines = ["【状态锚】晚高峰公交车厢中部，车顶白灯管亮着；王桂兰站在座旁偏左一步、面向车尾，林晓坐在蓝色塑料座椅上、背靠椅背。"]
    for k, d in enumerate(durs):
        lines.append("镜%d（%.1f-%.1f 秒）：%s，%s" % (
            k + 1, t0, t0 + d, shots[k]["size"],
            "下唇先动、上唇后跟，说完即闭；下颌抬着，重心前压约3厘米"))
        t0 += d
    g["prompt"] = "\n".join(lines)
    g["audio"] = {"note": "单句组，落在 5—12 秒区间。", "whitespace": 0.5, "silence": 0}
    g["event"] = "长组样例（%s，%s）" % (model, group_mode)
    g["node"] = ""
    return g


groups = [
    _long_group(gid + "-L01", "happywan", [5.0] * 6),
    _long_group(gid + "-L02【2.5模型】", "2.5-flash", [4.0] * 6),
]
# 编号需连续：改前缀保持一致
for i, g in enumerate(groups, 1):
    g["no"] = g["no"].replace(gid, "S99-XZ")

data = {
    "schema": "kwdata/1",
    "meta": dict(src["meta"], title="示例·长组模式（回归）",
                 mode="horizontal", aspect="4:3", resolution="1920x1440",
                 episode=99, default_model="happywan"),
    "story": src["story"],
    "anchors": src["anchors"],
    "groups": groups,
    "selfcheck": src["selfcheck"],
}
out = os.path.join(EX, "example_long.json")
json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("已生成 %s：%d 组，%.1f 秒" % (
    out, len(groups), sum(g["duration"] for g in groups)))
