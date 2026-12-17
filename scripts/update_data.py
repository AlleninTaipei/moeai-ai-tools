"""重新抓取 AI 工具庫資料, 產生 tools.js.

資料來源: 經濟部產業競爭力輔導團 AI 工具庫 (https://eii.nat.gov.tw/moeai-plus/ai-tools)
該網站的工具清單讀自一份公開的 Google Sheets, 本程式直接讀取同一份試算表.

用法: python scripts/update_data.py
輸出: 專案根目錄的 tools.js (不含廠商聯絡人與聯絡方式), 並寫入擷取日期
"""
import collections
import datetime
import json
import re
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

SHEET_ID = "18Hq6sUrweHmm_08AcFPBnQ8XypXJ7CM6"
CATS = ["人員及知識管理", "環境及設備管理", "原物料管理", "生產與品質管理", "行銷管理", "能源與碳排管理", "綜合或其他"]
ALIAS = {"資拓宏宇": "資拓宏宇國際"}
OUT = Path(__file__).resolve().parent.parent / "tools.js"


def fetch(sheet):
    url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?sheet={urllib.parse.quote(sheet)}"
    with urllib.request.urlopen(url, timeout=60) as r:
        t = r.read().decode("utf-8")
    return json.loads(t[t.index("{"): t.rindex("}") + 1])


def cell(x):
    v = (x or {}).get("v") if x else None
    if v is None:
        return ""
    if isinstance(v, float) and v == int(v):
        v = int(v)
    return str(v).strip()


def parse_price(p):
    p = p.replace("，", ",")
    ns = [int(m.replace(",", "")) for m in re.findall(r"\d{1,3}(?:,\d{3})+|\d{4,}", p)]
    ns = [n for n in ns if n >= 1000] + [int(float(m) * 10000) for m in re.findall(r"(\d+(?:\.\d+)?)\s*萬", p)]
    if not ns:
        ns = [int(m) for m in re.findall(r"(?:金額|價格)[:：\s]*(\d+)", p)]
    amt = min(ns) if ns else None
    mm = re.search(r"(\d+)\s*\(?\s*(?:個)?月", p) or re.search(r"月數[:：]?\s*(\d+)", p)
    mo = int(mm.group(1)) if mm else None
    if re.search(r"年訂閱|1年", p) and not mo:
        mo = 12
    bill = "買斷" if re.search(r"買斷|永久", p) else ("訂閱" if (mo or re.search(r"訂閱", p)) else "")
    return amt, mo, bill


def clean(v):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", v))


def vkey(v):
    k = re.sub(r"(股份)?有限公司$", "", clean(v)).replace("臺", "台")
    return ALIAS.get(k, k)


def main():
    rows = []
    for ci, c in enumerate(CATS):
        print("讀取", c)
        for r in fetch(c)["table"]["rows"]:
            v = [cell(x) for x in r["c"]][:9]
            v += [""] * (9 - len(v))
            if not any(v):
                continue
            no, src, ven, name, _, price, desc = v[:7]
            amt, mo, bill = parse_price(price)
            rows.append(dict(id=no, s="Tcloud" if src == "Tloud" else src, n=name, c=ci, p=price,
                             a=amt, m=mo, b=bill, d=desc,
                             vs=[clean(x) for x in ven.split("、") if x.strip()]))

    # 合併同一家公司的不同寫法, 以最完整的名稱為準
    grp = collections.defaultdict(collections.Counter)
    for r in rows:
        for x in r["vs"]:
            grp[vkey(x)][x] += 1
    canon = {k: max(c, key=lambda n: (len(n), c[n])) for k, c in grp.items()}
    for r in rows:
        r["vs"] = list(dict.fromkeys(canon[vkey(x)] for x in r["vs"]))

    body = ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows)
    today = datetime.date.today().isoformat()
    OUT.write_text(f'window.TOOLS_DATE="{today}";\nwindow.TOOLS=[\n' + body + "\n];\n", encoding="utf-8")
    print(f"完成: {len(rows)} 項工具, {len(canon)} 家供應商, 擷取日期 {today}, 寫入 {OUT}")


if __name__ == "__main__":
    main()
