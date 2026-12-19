import json
import urllib.request
import os
from datetime import datetime, timezone, timedelta

# ==========================
# 原作者源接口（固定）
# ==========================
SOURCE = "https://9280.kstore.vip/aiwex.json"

# ==========================
# key → 新 name（全局共用）
# ==========================
RENAME_MAP = {
    "Douban": "豆瓣┃推荐",
    "Wexconfig": "配置┃中心",
    "花卷": "花卷┃4K",
    "玩偶": "玩偶┃4K",
    "AiNewMuOu": "木偶┃4K",
    "AiNewDuoDuo": "多多┃4K",
    "WexHanXiaoQuan": "韩剧┃秒播",
    "WexAiGuaZi": "瓜子┃秒播",
    "WexAiGuLu": "咕噜┃秒播",
    "WexAiDuBoKu": "独播┃秒播",
    "WexAiYueYue": "闪电┃秒播",
    "WexAiWenCai": "文才┃秒播",
    "WexFengYe4K": "小枫┃秒播",
    "賤賤": "贱片┃秒播",
    "WexAiPingGuo": "苹果┃秒播",
    "WexAiJuZhi": "橘汁┃秒播",
    "下饭": "下饭┃秒播",
    "WexAiYiYs": "伊影┃秒播",
    "WexAiReBo": "热播┃秒播",
    "AppV7 | 大师兄": "师兄┃秒播",
    "AppV7 | 粉猪追剧": "粉猪┃秒播",
    "AppV7 | 追剧达人": "追剧┃秒播",
    "AppV7 | 小柚子": "柚子┃秒播",
    "AppV7 | 蒙太奇": "太奇┃秒播",
    "AppV7 | 小黄人": "黄人┃秒播",
    # 少儿类
    "ChildrenAiBaoBao": "宝宝┃儿歌",
    "ChildrenAiBeiWa": "贝贝┃儿歌",
    "ChildrenAiTuTu": "兔兔┃儿歌",
    "AnimeAiGongHeGuo": "共和┃动漫",
    "AnimeXiFan": "稀饭┃动漫",
    "AnimeCiYuanCheng": "次元┃动漫",
    "AnimeAiMoDu": "魔都┃动漫",
    "少儿教育": "少儿┃教育",
    "小学课堂": "小学┃课堂",
    "初中课堂": "初中┃课堂",
    "高中教育": "高中┃课堂",
}

# ==========================
# 三类站点 key 列表 + 输出文件
# ==========================
GROUPS = {
    "4K": {
        "file": "fish_4k.json",
        "keys": [
            "Douban",
            "Wexconfig",
            "AiNewMuOu",
            "花卷",
            "玩偶",
            "AiNewDuoDuo",
            "WexAiReBo",
            "WexAiJuZhi",
            "WexAiGuaZi",
            "WexAiGuLu",
            "WexAiDuBoKu",
            "WexAiYueYue",
            "WexAiWenCai",
            "WexFengYe4K",
            "賤賤",
            "WexAiPingGuo",
            "下饭",
            "AppV7 | 大师兄",
            "AppV7 | 粉猪追剧",
            "AppV7 | 追剧达人",
            "AppV7 | 小柚子",
            "AppV7 | 蒙太奇",
            "AppV7 | 小黄人",
            "WexAiYiYs",
            "WexHanXiaoQuan",
        ],
    },
    "纯秒播": {
        "file": "fish_miaobo.json",
        "keys": [
            "Douban",
            "WexAiReBo",
            "WexAiJuZhi",
            "WexAiGuaZi",
            "WexAiGuLu",
            "WexAiDuBoKu",
            "WexAiYueYue",
            "WexAiWenCai",
            "WexFengYe4K",
            "賤賤",
            "WexAiPingGuo",
            "下饭",
            "AppV7 | 大师兄",
            "AppV7 | 粉猪追剧",
            "AppV7 | 追剧达人",
            "AppV7 | 小柚子",
            "AppV7 | 蒙太奇",
            "AppV7 | 小黄人",
            "WexAiYiYs",
            "WexHanXiaoQuan",
        ],
    },
    "少儿": {
        "file": "fish_kids.json",
        "keys": [
            "ChildrenAiBaoBao",
            "ChildrenAiBeiWa",
            "ChildrenAiTuTu",
            "AnimeAiGongHeGuo",
            "AnimeXiFan",
            "AnimeCiYuanCheng",
            "AnimeAiMoDu",
            "少儿教育",
            "小学课堂",
            "初中课堂",
            "高中教育",
        ],
    },
}

# ==========================
# 读取 JSON
# ==========================
def load_json(file):
    with open(file, "r", encoding="utf-8") as f:
        return json.load(f)

# ==========================
# 保存 JSON
# ==========================
def save_json(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ==========================
# 获取源接口
# ==========================
def fetch_source():
    print()
    print("====================")
    print("正在获取接口:")
    print(SOURCE)
    print("====================")
    req = urllib.request.Request(
        SOURCE,
        headers={"User-Agent": "Mozilla/5.0"}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            text = response.read().decode("utf-8-sig")
            return json.loads(text)
    except Exception as e:
        raise Exception(f"接口获取失败: {e}")

# ==========================
# 按给定 key 列表生成站点数组
# ==========================
def build_sites(source_sites, keys):
    site_by_key = {s.get("key"): s for s in source_sites}
    result = []
    missing = []
    for key in keys:
        site = site_by_key.get(key)
        if not site:
            missing.append(key)
            continue
        new_site = site.copy()
        if key in RENAME_MAP:
            new_site["name"] = RENAME_MAP[key]
        result.append(new_site)
    return result, missing

# ==========================
# 主程序
# ==========================
def main():
    start_time = datetime.now()
    data = fetch_source()
    source_sites = data.get("sites", [])
    if not source_sites:
        raise Exception("源接口没有 sites 数据")

    print()
    print("====================")
    print("按分组生成站点文件...")
    print("====================")

    for group_name, cfg in GROUPS.items():
        sites, missing = build_sites(source_sites, cfg["keys"])
        if len(sites) == 0:
            print(f"⚠️ [{group_name}] 没有匹配到任何站点，跳过生成 {cfg['file']}")
            continue

        out = data.copy()
        out["sites"] = sites
        save_json(cfg["file"], out)

        print()
        print(f"---- [{group_name}] {cfg['file']} ----")
        print(f"站点数量: {len(sites)}")
        if missing:
            print("⚠️ 源接口缺少以下 key:")
            for k in missing:
                print("   -", k)
        for i, s in enumerate(sites, 1):
            print(f"{i:02d}. {s.get('name','')} [{s.get('key','')}]")

    # ==========================
    # UTC+8 时间
    # ==========================
    end_time = datetime.now(timezone(timedelta(hours=8)))
    print()
    print("====================")
    print("全部生成完成")
    print("耗时:", str(datetime.now() - start_time))
    print("时间:", end_time.strftime("%Y-%m-%d %H:%M:%S"))
    print("====================")

if __name__ == "__main__":
    main()
