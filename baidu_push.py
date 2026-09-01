#!/usr/bin/env python3
# Baidu 主动推送脚本 - 读取 sitemap 并推送
import urllib.request, urllib.parse, re, datetime, json, os

SITE = "www.952121.xyz"   # 百度推送 site 参数（识别格式）
URLBASE = "https://www.952121.xyz"  # 用于过滤 sitemap 里的完整 URL
TOKEN = "EfkuCHQANLvJVcoy"
SITEMAP = "/var/www/952121/public/sitemap.xml"
LOG = "/var/log/952121_baidu_push.log"

urls = []
try:
    xml = open(SITEMAP, encoding="utf-8").read()
    for m in re.finditer(r"<loc>(.*?)</loc>", xml):
        u = m.group(1).strip()
        if u.startswith(URLBASE):
            urls.append(u)
except Exception as e:
    print("sitemap err", e); raise SystemExit(1)

urls = list(dict.fromkeys(urls))

def push(batch):
    ep = "http://data.zz.baidu.com/urls?site=" + urllib.parse.quote(SITE, safe="") + "&token=" + TOKEN
    data = ("\n".join(batch)).encode()
    req = urllib.request.Request(ep, data=data, method="POST", headers={"Content-Type": "text/plain"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode()
    except Exception as e:
        try:
            return e.read().decode()
        except Exception:
            return str(e)

ok = fail = 0
for i in range(0, len(urls), 200):
    batch = urls[i:i+200]
    res = push(batch)
    try:
        j = json.loads(res)
        ok += j.get("success", 0)
        fail += j.get("not_same_site", 0) + (len(batch) if "error" in j else 0)
    except Exception:
        fail += len(batch)
    print(res)

with open(LOG, "a") as f:
    f.write("%s ok=%d fail=%d urls=%d\n" % (datetime.datetime.now().isoformat(), ok, fail, len(urls)))
print("done ok=%d fail=%d urls=%d" % (ok, fail, len(urls)))
