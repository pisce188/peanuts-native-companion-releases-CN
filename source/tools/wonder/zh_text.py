#!/usr/bin/env python3
"""Apply the Simplified Chinese interface to the generated Wonder manifest.

Run after tools/wonder/gen_manifest.py. It keeps the generator's 8:7 layout and
promotes its 1440x1080 wide layout to the default canvas; the original 1240x1080
geometry stays available as the narrow alternate.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "wide_layout"))
from add_wide_layout import promote_wide_default  # noqa: E402

MANIFEST = ROOT / "packages" / "SuperMarioWonder" / "dualscreen" / "manifest.json"
FONT_TXT = ROOT / "packages" / "SuperMarioWonder" / "dualscreen" / "wonder_font.txt"

NAME = "超级马力欧兄弟 惊奇 双屏伴侣"
PAGE_TITLES = {
    "Super Mario Bros. Wonder": "超级马力欧兄弟 惊奇",
    "Course": "关卡",
    "World map": "世界地图",
}
TEXT = {
    "WRONG PIPE!": "进错水管啦！",
    "This companion is for Super Mario Bros. Wonder Ver. 1.2.1.":
        "本伴侣适用于《超级马力欧兄弟 惊奇》1.2.1 版。",
    "THIS COMPANION IS FOR": "本伴侣适用于",
    "SUPER MARIO BROS. WONDER VER. 1.2.1": "超级马力欧兄弟 惊奇 1.2.1 版",
    "Install the latest game update, then come back through the right pipe.":
        "请先安装最新游戏更新，再从右边的管道回来。",
    "UPDATE THE GAME, THEN COME BACK": "请更新游戏后再回来",
    "Nothing is read from the game until then.": "在此之前不会读取游戏数据。",
    "START": "起点",
    "GOAL": "终点",
    "NEXT AREA": "下一区域",
    "SECRET": "秘密出口",
    "CHECK": "中间点",
    "AREA": "区域",
    "10-FLOWER COINS": "10花金币",
    "WORLD SEEDS": "惊奇种子",
    "CURRENT FORM": "当前形态",
    "ITEM BALLOON": "道具气球",
    "EMPTY": "空",
    "HOLD": "持有",
    "PAUSED": "已暂停",
    "OPEN COURSES": "开放关卡",
    "WORLD MAP": "世界地图",
    "SELECTED COURSE": "所选关卡",
    "Enter this course on the upper screen": "在上屏进入这个关卡",
    "Move onto a course to see its details": "把光标移到关卡上查看详情",
    "The map and counters remain live": "地图和计数会实时更新",
    "FLOWER KINGDOM": "花花王国",
    "World index - use Open Courses to travel in the game's menu":
        "世界索引——在游戏菜单中使用“开放关卡”移动",
    "Pipe-Rock Plateau": "水管岩平原",
    "Petal Isles": "花花群岛",
    "Fluff-Puff Peaks": "朵朵高山",
    "Shining Falls": "黄金瀑布",
    "Sunbaked Desert": "日光沙漠",
    "Fungi Mines": "菌菌采掘场",
    "Deep Magma Bog": "岩浆树海",
    "Bowser's Castle": "库巴城堡",
    "Special World": "特殊世界",
}
WORLDS = ["", "水管岩平原", "花花群岛", "朵朵高山", "黄金瀑布", "日光沙漠",
          "菌菌采掘场", "岩浆树海", "库巴城堡", "特殊世界"]
POWER_CAPS = ["小个子", "超级", "火焰", "大象", "", "", "钻头", "", "", "泡泡"]
TABLE_TEXT = {
    "world": WORLDS,
    "world_caps": WORLDS,
    "world_live": [""] + ["实时 - " + name for name in WORLDS[1:]],
    "power_caps": POWER_CAPS,
}
SUFFIX_TEXT = {
    " WONDER SEEDS": " 惊奇种子",
    " THIS RUN": " 本关",
}


def main() -> int:
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    man["name"] = NAME
    for table, values in TABLE_TEXT.items():
        if table in man.get("tables", {}):
            man["tables"][table] = values
    for page in man.get("pages", []):
        title = page.get("title")
        if isinstance(title, str):
            page["title"] = PAGE_TITLES.get(title, title)
        for widget in page.get("widgets", []):
            text = widget.get("text")
            if isinstance(text, str):
                widget["text"] = TEXT.get(text, text)
            suffix = widget.get("suffix")
            if isinstance(suffix, str):
                widget["suffix"] = SUFFIX_TEXT.get(suffix, suffix)
    # The Chinese game font (Font_CNzh) has the glyphs for the localized labels; the Latin
    # Nin-SuperMarioBros font has none, so Chinese text would draw as blank.
    man["font_atlas"] = "module:wonder:font/FZRuiZHK_Cu:30"
    man = promote_wide_default(man)
    MANIFEST.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    FONT_TXT.write_text(
        "# Game font for the companion pages: <font in /Font/Font_CNzh.Nin_NX_NVN.bfarc.zs>:<cap height px>.\n"
        "# The module rasterises it from the player's own romfs; nothing is shipped.\n"
        "FZRuiZHK_Cu:30\n", encoding="utf-8")
    print(MANIFEST)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
