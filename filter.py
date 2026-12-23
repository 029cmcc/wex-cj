import json
import urllib.request
import os
import time
from datetime import datetime, timezone, timedelta

# ==========================
# 原作者源接口（固定）
# ==========================
SOURCE = "https://9280.kstore.vip/aiwex.json"

# ==========================
# key → 新 name（纯秒播使用）
# ==========================
RENAME_MAP = {
    "Douban": "豆瓣┃推荐",
    "WexAiReBo": "热播┃秒播",
    "WexAiJuZhi": "橘汁┃秒播",
    "WexAiGuaZi": "瓜子┃秒播",
    "WexAiGuLu": "咕噜┃秒播",
    "WexAiDuBoKu": "独播┃秒播",
    "WexAiYueYue": "闪电┃秒播",
    "WexAiWenCai": "文才┃秒播",
    "WexFengYe4K": "小枫┃秒播",
    "賤賤": "贱片┃秒播",
    "WexAiPingGuo": "苹果┃秒播",
    "下饭": "下饭┃秒播",
    "AppV7 | 大师兄": "师兄┃秒播",
    "AppV7 | 粉猪追剧": "粉猪┃秒播",
    "AppV7 | 追剧达人": "追剧┃秒播",
    "AppV7 | 小柚子": "柚子┃秒播",
    "AppV7 | 蒙太奇": "太奇┃秒播",
    "AppV7 | 小黄人": "黄人┃秒播",
    "WexAiYiYs": "伊影┃秒播",
    "WexHanXiaoQuan": "韩剧┃秒播",
}

# ==========================
# 纯秒播站点 key 列表 + 输出文件
# ==========================
KEYS = [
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
]

OUTPUT_FILE = "fish_mb.json"

# ==========================
# 同步间隔（秒）：6 小时
# ==========================
SYNC_INTERVAL = 6 * 3600   # 21600 秒

# ==========================
# 保存 JSON（原子写入，避免写一半被读到）
# ==========================
def save_json(file, data):
    tmp = file + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, file)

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
# 单次采集同步
# ==========================
def sync_once():
    start_time = datetime.now()
    data = fetch_source()
    source_sites = data.get("sites", [])
    if not source_sites:
        raise Exception("源接口没有 sites 数据")

    print()
    print("====================")
    print("生成纯秒播站点文件...")
    print("====================")

    sites, missing = build_sites(source_sites, KEYS)
    if len(sites) == 0:
        print(f"⚠️ 没有匹配到任何站点，跳过生成 {OUTPUT_FILE}")
        return

    out = data.copy()
    out["sites"] = sites
    save_json(OUTPUT_FILE, out)

    print()
    print(f"---- [纯秒播] {OUTPUT_FILE} ----")
    print(f"站点数量: {len(sites)}")
    if missing:
        print("⚠️ 源接口缺少以下 key:")
        for k in missing:
            print("   -", k)
    for i, s in enumerate(sites, 1):
        print(f"{i:02d}. {s.get('name','')} [{s.get('key','')}]")

    end_time = datetime.now(timezone(timedelta(hours=8)))
    print()
    print("====================")
    print("本次同步完成")
    print("耗时:", str(datetime.now() - start_time))
    print("时间:", end_time.strftime("%Y-%m-%d %H:%M:%S"))
    print("====================")

# ==========================
# 主程序：每 6 小时同步一次
# ==========================
def main():
    print("定时同步已启动：每 6 小时同步一次（Ctrl+C 退出）")
    while True:
        try:
            sync_once()
        except Exception as e:
            print(f"⚠️ 本次同步失败: {e}")

        next_run = datetime.now() + timedelta(seconds=SYNC_INTERVAL)
        print(f"下次同步时间: {next_run.strftime('%Y-%m-%d %H:%M:%S')}")
        time.sleep(SYNC_INTERVAL)

if __name__ == "__main__":
    main()
