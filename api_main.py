#!/usr/bin/env python3
# 952121 API - FastAPI 后端
from fastapi import FastAPI, Request, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse, Response
import uuid, datetime, time, os, subprocess, tempfile, shutil
from collections import defaultdict, deque

app = FastAPI(title="952121 API", version="0.1")

WINDOW = 60
MAX = 120
hits = defaultdict(deque)

def allowed(ip):
    now = time.time()
    d = hits[ip]
    while d and d[0] < now - WINDOW:
        d.popleft()
    d.append(now)
    return len(d) <= MAX

@app.middleware("http")
async def rate_limit(request: Request, call_next):
    ip = request.client.host
    if not allowed(ip):
        raise HTTPException(429, "rate limit exceeded")
    return await call_next(request)

@app.get("/health")
def health():
    return {"ok": True, "time": datetime.datetime.now().isoformat()}

@app.get("/geo")
def geo(request: Request):
    # Cloudflare 代理会带 CF-IPCountry 请求头
    country = request.headers.get("cf-ipcountry") or request.headers.get("x-cf-ipcountry") or ""
    return {"country": country}

@app.get("/api/uuid")
def api_uuid():
    return {"uuid": str(uuid.uuid4()), "count": 1}

@app.get("/api/ip")
def api_ip(request: Request):
    return {"ip": request.client.host}

@app.get("/api/time")
def api_time():
    return {"unix": int(time.time()), "iso": datetime.datetime.now().isoformat()}

@app.post("/convert")
async def convert(file: UploadFile = File(...), to: str = Form("pdf")):
    allowed = {"pdf", "docx", "txt", "html", "odt", "rtf"}
    if to not in allowed:
        raise HTTPException(400, "unsupported target: " + to)
    data = await file.read()
    if len(data) > 20 * 1024 * 1024:
        raise HTTPException(413, "file too large (max 20MB)")
    # 临时目录转换
    tmp = tempfile.mkdtemp(prefix="conv_")
    try:
        ext = os.path.splitext(file.filename or "a.docx")[1].lstrip(".") or "docx"
        src = os.path.join(tmp, "input." + ext)
        outdir = os.path.join(tmp, "out")
        os.makedirs(outdir, exist_ok=True)
        with open(src, "wb") as f:
            f.write(data)
        # 过滤掉 target_format 参数中可能的注入
        subprocess.run(["soffice", "--headless", "--convert-to", to, "--outdir", outdir, src],
                       check=True, capture_output=True, timeout=120)
        out_files = os.listdir(outdir)
        if not out_files:
            raise HTTPException(500, "conversion produced no output")
        out_path = os.path.join(outdir, out_files[0])
        with open(out_path, "rb") as f:
            content = f.read()
        return Response(content=content, media_type="application/octet-stream",
                        headers={"Content-Disposition": 'attachment; filename="' + out_files[0] + '"'})
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "conversion timeout")
    except subprocess.CalledProcessError:
        raise HTTPException(500, "conversion failed")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
