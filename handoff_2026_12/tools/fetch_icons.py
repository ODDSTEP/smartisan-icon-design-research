#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
按包名 / 批次 / 尺寸从 GitHub 仓库 icons_library 免 token 按需下载图标（带 MD5 校验）。
用法示例：
  python3 fetch_icons.py --pkg com.clov4r.android.nil --size both --out ./mobo_all
  python3 fetch_icons.py --pkg org.zydz.tools --batch 终版3 --size 2048 --out ./iq_t3
  python3 fetch_icons.py --pkg org.tvp.kirikiroid2 --batch 终版11 --size 512 --out ./kiri_t11
  python3 fetch_icons.py --category 官方 --app 皮皮喵 --size all --out ./pp_ref
参数：
  --pkg     包名（精确匹配 manifest 中的 pkg 字段；也可用 --app 匹配应用名）
  --app     应用名（支持子串匹配）
  --batch   批次名子串（如 "终版11"、"终版3"、"修订版"、"V13"、"终版12"、"高清化"）
  --size    512 | 2048 | native | both | all （默认 both=512+2048）
  --out     输出目录（默认 ./icons_download）
  --limit   最多下载多少张（默认 0 表示不限）
"""
import argparse, hashlib, json, os, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib.request

MANIFEST_URL = "https://raw.githubusercontent.com/ODDSTEP/smartisan-icon-design-research/main/icons_library/INDEX/manifest.json"

def http_get(url, timeout=120, retries=5):
    import time
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "curl/7.88"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:
            last_err = e
            code = getattr(e, "code", None)
            # 4xx（非 429）说明链接/权限本身有问题，快速失败；5xx/429/网络异常自动退避重试
            if code is not None and 400 <= code < 500 and code != 429:
                raise
            time.sleep(2 * attempt)
    raise RuntimeError(f"下载多次失败: {url} last_err={last_err}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pkg", default="")
    ap.add_argument("--app", default="")
    ap.add_argument("--batch", default="")
    ap.add_argument("--category", default="")
    ap.add_argument("--size", default="both", choices=["512", "2048", "native", "both", "all"])
    ap.add_argument("--out", default="./icons_download")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()

    data = json.loads(http_get(MANIFEST_URL).decode("utf-8"))
    files = data["files"]
    picked = []
    for f in files:
        if a.pkg and f["pkg"] != a.pkg:
            # 早期错拼包名归并提示：同时允许 org.tvp.kirikiri2 与 org.zyzd.tools 匹配主包名
            alias = {"org.tvp.kirikiroid2": ["org.tvp.kirikiri2"], "org.zydz.tools": ["org.zyzd.tools"]}
            if f["pkg"] not in alias.get(a.pkg, []):
                continue
        if a.app and a.app not in f["app"]:
            continue
        if a.batch and a.batch not in f["batch"]:
            continue
        if a.category and a.category not in f["category"]:
            continue
        sk = f["size_kind"]
        if a.size == "512" and "512" not in sk:
            continue
        if a.size == "2048" and "2048" not in sk:
            continue
        if a.size == "native" and "原生分辨率" not in sk:
            continue
        if a.size == "both" and ("512" not in sk and "2048" not in sk):
            continue
        picked.append(f)
    if a.limit > 0:
        picked = picked[:a.limit]
    if not picked:
        print("没有匹配的文件。请检查 --pkg / --batch 参数（批次名见 INDEX/全部文件总索引.csv）。")
        sys.exit(1)
    print(f"匹配 {len(picked)} 个文件，开始免 token 下载到 {a.out} ...")
    os.makedirs(a.out, exist_ok=True)

    def dl(f):
        rel = f["path"].replace("icons_library/", "", 1)
        dst = os.path.join(a.out, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.exists(dst):
            b = open(dst, "rb").read()
            if hashlib.md5(b).hexdigest() == f["md5"]:
                return (f["path"], "cached-ok")
        b = http_get(f["raw_url"])
        md = hashlib.md5(b).hexdigest()
        if md != f["md5"]:
            raise RuntimeError(f"MD5 不一致: {f['path']} got={md} exp={f['md5']}")
        open(dst, "wb").write(b)
        return (f["path"], f"{len(b)//1024}KB ok")

    ok = 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(dl, f): f for f in picked}
        for fu in as_completed(futs):
            try:
                p, st = fu.result()
                ok += 1
                if ok <= 10 or ok == len(picked):
                    print(f"  [{ok}/{len(picked)}] {st} {p}")
            except Exception as e:
                print(f"  [FAIL] {futs[fu]['path']}: {e}")
    print(f"完成 {ok}/{len(picked)}。")

if __name__ == "__main__":
    main()
