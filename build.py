#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""952121.xyz 静态站点生成器 v0.2 (Phase 1)"""
import os, json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools_extra import TOOLS_EXTRA, ICONS_EXTRA, CONTROLS_EXTRA, JS_EXTRA
from tools_extra2 import TOOLS_EXTRA2, ICONS_EXTRA2, CONTROLS_EXTRA2, JS_EXTRA2
from tools_extra3 import TOOLS_EXTRA3, ICONS_EXTRA3, CONTROLS_EXTRA3, JS_EXTRA3

ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(ROOT, "public")
BAIDU_META = '<meta name="baidu-site-verification" content="codeva-tU6Y34cdLC" />'
BASE = "https://www.952121.xyz"
PAYPAL = True
GEO_JS = ('<script>fetch("%s/geo").then(function(r){return r.json()}).then(function(d){var c=(d.country||"").toUpperCase();var a=document.querySelector(".alipay"),p=document.querySelector(".paypal"),x=document.getElementById("donate");if(c==="CN"&&a&&p){x.insertBefore(a,p)}else if(a&&p){x.insertBefore(p,a)}}).catch(function(){})</script>' % BASE)

TOOLS = [
 dict(slug="uuid-generator", cat="dev", zh="UUID 生成器", en="UUID Generator",
      zh_desc="在线 UUID 生成器，支持 v4 批量生成随机唯一标识，方便开发与测试。",
      en_desc="Online UUID generator. Generate v4 UUIDs in bulk for development and testing."),
 dict(slug="json-formatter", cat="dev", zh="JSON 格式化", en="JSON Formatter",
      zh_desc="在线 JSON 格式化与校验工具，一键美化、压缩、验证 JSON，错误定位精确。",
      en_desc="Online JSON formatter and validator. Beautify, minify, validate JSON with precise errors."),
 dict(slug="hash-generator", cat="dev", zh="哈希计算 MD5/SHA", en="Hash Generator",
      zh_desc="在线 MD5、SHA1、SHA256、SHA512 哈希计算器，输入文本即时生成哈希值。",
      en_desc="Online MD5, SHA1, SHA256, SHA512 hash generator. Instant hash of your text."),
 dict(slug="base64", cat="dev", zh="Base64 编解码", en="Base64 Encode/Decode",
      zh_desc="在线 Base64 编码/解码工具，支持文本与文件转 Base64，即时转换。",
      en_desc="Online Base64 encode/decode tool. Convert text to and from Base64 instantly."),
 dict(slug="password-generator", cat="security", zh="密码生成器", en="Password Generator",
      zh_desc="免费在线强密码生成器，自定义长度、大小写、数字、符号，生成高强度密码。",
      en_desc="Free strong password generator. Customize length, letters, numbers, symbols."),
 dict(slug="timestamp-converter", cat="dev", zh="时间戳转换", en="Timestamp Converter",
      zh_desc="在线 Unix 时间戳与日期互转，支持秒/毫秒，多时区。",
      en_desc="Online Unix timestamp converter. Convert timestamps to dates and back, seconds/ms."),
 dict(slug="color-converter", cat="design", zh="颜色转换 HEX/RGB", en="Color Converter",
      zh_desc="在线颜色转换器，HEX、RGB、HSL 互转，含取色器与颜色预览。",
      en_desc="Online color converter. Convert between HEX, RGB, HSL with picker and preview."),
 dict(slug="qr-code-generator", cat="design", zh="二维码生成器", en="QR Code Generator",
      zh_desc="免费在线二维码生成器，支持带 Logo、自定义颜色与尺寸，下载 PNG/SVG。",
      en_desc="Free online QR code generator. Create custom QR codes with logo and colors."),
 dict(slug="url-encoder", cat="dev", zh="URL 编码/解码", en="URL Encoder", zh_desc="在线 URL 编码/解码工具，处理特殊字符与中文链接。", en_desc="Online URL encode/decode tool. Handle special chars and Chinese links."),
 dict(slug="word-counter", cat="text", zh="字数统计", en="Word Counter", zh_desc="在线字数统计，统计字符、单词、行数。", en_desc="Online word & character counter: chars, words, lines."),
 dict(slug="case-converter", cat="text", zh="大小写转换", en="Case Converter", zh_desc="在线大小写转换：大写、小写、驼峰等。", en_desc="Online case converter: upper, lower, title case."),
 dict(slug="markdown-to-html", cat="dev", zh="Markdown 转 HTML", en="Markdown to HTML", zh_desc="在线把 Markdown 转成 HTML，即时预览。", en_desc="Convert Markdown to HTML online with live preview."),
 dict(slug="binhex-converter", cat="dev", zh="进制转换", en="Binary/Hex Converter", zh_desc="在线二进制/八进制/十进制/十六进制互转。", en_desc="Online binary, octal, decimal, hex converter."),
 dict(slug="regex-tester", cat="dev", zh="正则测试", en="Regex Tester", zh_desc="在线正则表达式测试，实时匹配结果。", en_desc="Online regex tester with real-time matching."),
 dict(slug="lorem-ipsum", cat="text", zh="Lorem Ipsum 生成", en="Lorem Ipsum Generator", zh_desc="在线 Lorem Ipsum 占位文本生成器。", en_desc="Online Lorem Ipsum placeholder text generator."),
 dict(slug="unit-converter", cat="converter", zh="单位换算", en="Unit Converter", zh_desc="在线单位换算：长度、重量、温度等。", en_desc="Online unit converter: length, weight, temperature."),
 dict(slug="bytes-converter", cat="converter", zh="字节单位换算", en="Byte Converter", zh_desc="在线文件大小换算：B/KB/MB/GB/TB。", en_desc="Online byte/file size converter: B, KB, MB, GB, TB."),
 dict(slug="text-reverse", cat="text", zh="文本反转", en="Reverse Text", zh_desc="在线反转文本，测试与趣味。", en_desc="Reverse text online, fun for testing."),
 dict(slug="ip-lookup", cat="dev", zh="IP 查询", en="IP Lookup", zh_desc="在线查询你的 IP 地址。", en_desc="Look up your IP address online."),
]

CATS = dict(dev="开发 / Developer", security="安全 / Security", design="设计 / Design", text="文本 / Text", converter="换算 / Converter", generator="生成 / Generator", math="数学 / Math", date="日期 / Date", image="图片 / Image", document="文档 / Document")
ICONS = {"uuid-generator":"🧩","json-formatter":"🧾","hash-generator":"🔐","base64":"🔡","password-generator":"🔑","timestamp-converter":"🕒","color-converter":"🎨","qr-code-generator":"🔳","url-encoder":"🔗","word-counter":"🔤","case-converter":"🔠","markdown-to-html":"📝","binhex-converter":"🧮","regex-tester":"🪄","lorem-ipsum":"📃","unit-converter":"📐","bytes-converter":"💾","text-reverse":"🔄","ip-lookup":"🌐"}

COMPLIANCE = {
 "privacy": ("隐私政策", "Privacy Policy", "We respect your privacy: all tools run locally in your browser and no data is uploaded to our server. We only keep basic anonymous access logs for analytics, never collecting personal identity."),
 "terms": ("服务条款", "Terms of Service", "This site provides free online tools for lawful use only. Tools are provided as-is without guarantee of accuracy or availability; by using this site you agree to the disclaimer."),
 "about": ("关于本站", "About Us", "952121 Tools is a free collection of online tools to help you quickly finish common tasks (generators, converters, formatters). Bilingual (zh/en), available anywhere."),
 "cookie": ("Cookie 说明", "Cookie Policy", "This site may use minimal cookies for basic functionality and statistics (e.g. access analytics). We do not use cookies for ad tracking; see the Privacy Policy."),
}

CSS = """
:root{--bg:#f6f5f1;--surface:#ffffff;--ink:#17161f;--muted:#6d6d7c;--line:#eae7e1;--accent:#4f46e5;--accent2:#f59e0b;--accent-soft:#efedfd;--r:16px;--sh:0 12px 34px rgba(23,22,40,.07)}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{font-family:'Manrope',system-ui,-apple-system,sans-serif;color:var(--ink);background:var(--bg);margin:0;-webkit-font-smoothing:antialiased;line-height:1.6;position:relative;min-height:100vh}
body::before{content:"";position:fixed;inset:0;z-index:-1;background:radial-gradient(640px 320px at 12% -2%,rgba(79,70,229,.10),transparent 60%),radial-gradient(560px 320px at 92% 6%,rgba(245,158,11,.10),transparent 60%),var(--bg)}
header{position:sticky;top:0;z-index:20;display:flex;justify-content:space-between;align-items:center;padding:16px 28px;background:rgba(246,245,241,.82);backdrop-filter:saturate(140%) blur(10px);border-bottom:1px solid var(--line)}
.logo{font-family:'Sora',sans-serif;font-weight:800;color:var(--ink);text-decoration:none;font-size:19px;letter-spacing:-.4px;display:flex;align-items:center;gap:9px}
.logo .mark{width:26px;height:26px;border-radius:8px;background:linear-gradient(135deg,var(--accent),var(--accent2));display:inline-block;box-shadow:0 4px 12px rgba(79,70,229,.35)}
nav a{color:var(--muted);text-decoration:none;font-size:14px;font-weight:600;margin-left:12px}
nav a:hover{color:var(--ink)}
main{max-width:1040px;margin:0 auto;padding:36px 24px 64px}
.hero{text-align:center;padding:44px 0 8px;animation:fade .6s ease}
.hero .eyebrow{display:inline-block;font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--accent);background:var(--accent-soft);padding:6px 14px;border-radius:99px;margin-bottom:16px}
.hero h1{font-family:'Sora',sans-serif;font-size:clamp(30px,5vw,48px);line-height:1.1;letter-spacing:-1.5px;margin:0 0 14px;background:linear-gradient(120deg,var(--ink),#33324a);-webkit-background-clip:text;background-clip:text;color:transparent}
.hero h1 em{font-style:normal;background:linear-gradient(120deg,var(--accent),var(--accent2));-webkit-background-clip:text;background-clip:text;color:transparent}
.hero p{color:var(--muted);font-size:17px;max-width:600px;margin:0 auto}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:16px;margin-top:20px}
.card{border:1px solid var(--line);border-radius:var(--r);padding:20px;text-decoration:none;color:inherit;background:var(--surface);transition:transform .25s,box-shadow .25s,border-color .25s;animation:up .5s ease both}
.card:hover{transform:translateY(-6px);border-color:var(--accent);box-shadow:0 18px 44px rgba(79,70,229,.16)}
.card .ico{width:44px;height:44px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:22px;background:var(--accent-soft);margin-bottom:12px;transition:transform .25s}
.card:hover .ico{transform:scale(1.12) rotate(-4deg)}
.card h3{font-family:'Sora',sans-serif;margin:0 0 6px;font-size:17px;color:var(--ink)}
.card p{margin:0;color:var(--muted);font-size:13px;line-height:1.5}
.feat{background:linear-gradient(180deg,#fff,#f5f3ff);border:1px solid #e4e0f8;border-radius:18px;padding:16px 16px 22px;margin-top:16px}
.card.feat{border-color:#ddd6fb;background:#fff}
.cat{margin-top:36px;font-size:15px;font-weight:800;letter-spacing:.02em;color:var(--muted);text-transform:uppercase;border-bottom:1px solid var(--line);padding-bottom:12px;display:flex;align-items:center;gap:8px}
.cat::before{content:"";width:4px;height:18px;border-radius:4px;background:linear-gradient(var(--accent),var(--accent2))}
.wrap{max-width:720px;margin:0 auto;animation:fade .5s ease}
.wrap h1{font-family:'Sora',sans-serif;font-size:34px;letter-spacing:-1px;margin:0 0 8px}
.wrap>p{color:var(--muted);font-size:16px;margin:0 0 22px}
.box{padding:22px;border:1px solid var(--line);border-radius:var(--r);margin-top:8px;background:var(--surface);box-shadow:var(--sh);border-top:3px solid transparent;background-image:linear-gradient(#fff,#fff),linear-gradient(120deg,var(--accent),var(--accent2));background-origin:border-box;background-clip:padding-box,border-box}
label{font-size:13px;font-weight:700;color:var(--muted);display:block;margin:10px 0 6px}
textarea,select,input[type=text],input[type=number]{width:100%;padding:13px 15px;border:1px solid var(--line);border-radius:12px;font-size:15px;background:#fbfbf9;color:var(--ink);transition:border-color .2s,box-shadow .2s}
textarea:focus,input:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 3px rgba(79,70,229,.15)}
#out{margin:14px 0 0;padding:14px 16px;background:#0f0e17;color:#e6e6f0;border-radius:12px;min-height:40px;font-family:'SF Mono',Menlo,monospace;font-size:13px;white-space:pre-wrap;word-break:break-all}
button{padding:13px 22px;background:linear-gradient(120deg,var(--accent),#6366f1);color:#fff;border:none;border-radius:12px;font-size:15px;font-weight:700;cursor:pointer;margin-top:16px;box-shadow:0 8px 20px rgba(79,70,229,.28);transition:transform .15s,box-shadow .15s}
button:hover{transform:translateY(-2px);box-shadow:0 12px 28px rgba(79,70,229,.34)}
.faq{margin-top:28px}.faq h2{font-family:'Sora',sans-serif;font-size:20px}
.faq details{border:1px solid var(--line);border-radius:12px;padding:13px 16px;margin:10px 0;background:var(--surface)}
.faq summary{font-weight:700;cursor:pointer}
.donate{margin-top:40px;padding:26px;border:1px solid var(--line);border-radius:var(--r);text-align:center;background:linear-gradient(180deg,#fff, #faf9ff)}
.donate h3{font-family:'Sora',sans-serif;margin:0 0 8px;font-size:20px}
.donate p{margin:0 0 18px;color:var(--muted)}
.donate-btns{display:flex;gap:16px;justify-content:center;align-items:center;flex-wrap:wrap}
.pay{display:flex;flex-direction:column;align-items:center;gap:6px}
.pay .qr{width:150px;height:150px;object-fit:contain;border:1px solid var(--line);border-radius:12px;background:#fff}
.pay div{font-size:13px;color:var(--muted)}
footer{text-align:center;padding:34px 20px;color:var(--muted);font-size:13px;border-top:1px solid var(--line)}
footer a{color:var(--accent);text-decoration:none}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes up{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@media(max-width:640px){main{padding:24px 18px 48px}.grid{grid-template-columns:1fr 1fr}.hero h1{font-size:32px}}
"""

TOOL_JS = {
 "uuid-generator": "var n=+document.getElementById('n').value;var a=[];for(var i=0;i<n;i++){a.push(crypto.randomUUID())}document.getElementById('out').textContent=a.join('\\n')",
 "json-formatter": "try{var o=JSON.parse(document.getElementById('in').value);document.getElementById('out').textContent=JSON.stringify(o,null,2)}catch(e){document.getElementById('out').textContent='JSON 错误: '+e.message}",
 "hash-generator": "var s=document.getElementById('in').value;async function h(a,b){var buf=await crypto.subtle.digest(a,new TextEncoder().encode(s));return [...new Uint8Array(buf)].map(x=>x.toString(16).padStart(2,'0')).join('')}h('SHA-256').then(x=>{document.getElementById('out').textContent='SHA-256: '+x})",
 "base64": "var s=document.getElementById('in').value;document.getElementById('out').textContent=btoa(unescape(encodeURIComponent(s)))",
 "password-generator": "var len=+document.getElementById('n').value;var c='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*';var o='';for(var i=0;i<len;i++)o+=c[Math.floor(Math.random()*c.length)];document.getElementById('out').textContent=o",
 "timestamp-converter": "var v=document.getElementById('in').value.trim();if(!isNaN(v)){var d=+v>1e12?new Date(+v):new Date(+v*1000);document.getElementById('out').textContent=d.toString()}",
 "color-converter": "var v=document.getElementById('in').value.trim();var m=v.replace('#','');if(m.length>3){var r=parseInt(m.slice(0,2),16),g=parseInt(m.slice(2,4),16),b=parseInt(m.slice(4,6),16);document.getElementById('out').textContent='rgb('+r+','+g+','+b+')'}",
 "qr-code-generator": "document.getElementById('out').textContent=document.getElementById('in').value",
 "url-encoder": "var s=document.getElementById('in').value;document.getElementById('out').textContent='ENCODE:\n'+encodeURIComponent(s)+'\n\nDECODE:\n'+decodeURIComponent(s)",
 "word-counter": "var s=document.getElementById('in').value;var w=(s.trim().match(/\\S+/g)||[]).length;document.getElementById('out').textContent='字符: '+s.length+' 词数: '+w+' 行数: '+(s.split(/\\n/).length-1)",
 "case-converter": "var s=document.getElementById('in').value;document.getElementById('out').textContent='UPPERCASE:\n'+s.toUpperCase()+'\n\nlowercase:\n'+s.toLowerCase()",
 "markdown-to-html": "var s=document.getElementById('in').value;var h=s.replace(/&/g,'&amp;').replace(/</g,'&lt;');h=h.replace(/^### (.*)$/gm,'<h3>$1</h3>').replace(/^## (.*)$/gm,'<h2>$1</h2>').replace(/^# (.*)$/gm,'<h1>$1</h1>').replace(/\\*\\*(.*?)\\*\\*/g,'<b>$1</b>').replace(/\\n/g,'<br>');document.getElementById('out').innerHTML=h",
 "binhex-converter": "var v=parseInt(document.getElementById('in').value,10);if(!isNaN(v)){document.getElementById('out').textContent='BIN: '+v.toString(2)+'\\nOCT: '+v.toString(8)+'\\nHEX: '+v.toString(16).toUpperCase()}",
 "regex-tester": "try{var re=new RegExp(document.getElementById('pat').value,'g');var m=document.getElementById('in').value.match(re)||[];document.getElementById('out').textContent='match '+m.length+':\\n'+m.join('\\n')}catch(e){document.getElementById('out').textContent='regex error: '+e.message}",
 "lorem-ipsum": "var n=+document.getElementById('n').value;var w='lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et dolore magna aliqua';var o='';for(var i=0;i<n;i++){o+=w+'.\\n\\n'}document.getElementById('out').textContent=o",
 "unit-converter": "var s=document.getElementById('in').value.trim();var m=s.match(/^([\\d.]+)\\s*(km|m|cm|mm)$/i);if(m){var v=parseFloat(m[1]);var u=m[2].toLowerCase();var o={};o.km=(u=='km'?v:(u=='m'?v/1000:(u=='cm'?v/100000:v/1000000)));o.m=(u=='km'?v*1000:(u=='m'?v:(u=='cm'?v/100:v/1000)));o.cm=(u=='km'?v*100000:(u=='m'?v*100:(u=='cm'?v:v/10)));o.mm=(u=='km'?v*1000000:(u=='m'?v*1000:(u=='cm'?v*10:v)));o=Object.keys(o).map(function(k){return k+': '+o[k]}).join('\\n');document.getElementById('out').textContent=o}else{document.getElementById('out').textContent='格式: 1000m / 1km / 500cm'}",
 "bytes-converter": "var s=document.getElementById('in').value.trim();var m=s.match(/^([\\d.]+)\\s*(B|KB|MB|GB|TB)$/i);if(m){var v=parseFloat(m[1]);var u=m[2].toUpperCase();var x={B:1,KB:1024,MB:1048576,GB:1073741824,TB:1099511627776};var b=v*x[u];var o={};for(var k in x){o[k]=(b/x[k]).toFixed(2)}o=Object.keys(o).map(function(k){return k+': '+o[k]}).join('\\n');document.getElementById('out').textContent=o}",
 "text-reverse": "var s=document.getElementById('in').value;document.getElementById('out').textContent=s.split('').reverse().join('')",
 "ip-lookup": "fetch('/api/ip').then(function(r){return r.json()}).then(function(d){document.getElementById('out').textContent='Your IP: '+d.ip}).catch(function(){document.getElementById('out').textContent='获取失败'})",
}
CONTROLS = {
 "uuid-generator": "<label>数量</label><input id='n' type='number' value='5' min='1' max='50'>",
 "json-formatter": "<textarea id='in' rows='6' placeholder='粘贴 JSON'></textarea>",
 "hash-generator": "<textarea id='in' rows='4' placeholder='输入文本'></textarea>",
 "base64": "<textarea id='in' rows='5' placeholder='输入文本'></textarea>",
 "password-generator": "<label>长度</label><input id='n' type='number' value='16' min='8' max='64'>",
 "timestamp-converter": "<input id='in' type='text' placeholder='输入时间戳或日期'>",
 "color-converter": "<input id='in' type='text' placeholder='HEX 如 #ff0000'>",
 "qr-code-generator": "<textarea id='in' rows='3' placeholder='输入网址或文本'></textarea>",
 "url-encoder": "<textarea id='in' rows='4' placeholder='输入文本或URL'></textarea>",
 "word-counter": "<textarea id='in' rows='5' placeholder='输入文本'></textarea>",
 "case-converter": "<textarea id='in' rows='4' placeholder='输入文本'></textarea>",
 "markdown-to-html": "<textarea id='in' rows='6' placeholder='输入 Markdown'></textarea>",
 "binhex-converter": "<input id='in' type='text' placeholder='十进制数字'>",
 "regex-tester": "<input id='pat' type='text' placeholder='正则 如 d+'><textarea id='in' rows='4' placeholder='测试文本'></textarea>",
 "lorem-ipsum": "<label>段落数</label><input id='n' type='number' value='3' min='1' max='10'>",
 "unit-converter": "<input id='in' type='text' placeholder='如 1000m 或 1km'>",
 "bytes-converter": "<input id='in' type='text' placeholder='如 1024KB'>",
 "text-reverse": "<textarea id='in' rows='3' placeholder='输入文本'></textarea>",
 "ip-lookup": "",
}

FORM_SPEC = {"word-to-pdf":"pdf", "docx-to-pdf":"pdf", "pdf-to-word":"docx", "pdf-to-docx":"docx", "txt-to-pdf":"pdf", "pdf-to-txt":"txt"}
FORM_TOOLS = [
 dict(slug="word-to-pdf", cat="document", zh="Word 转 PDF", en="Word to PDF", zh_desc="在线把 Word(.doc/.docx) 转成 PDF，保留排版。", en_desc="Convert Word (.doc/.docx) to PDF online."),
 dict(slug="pdf-to-word", cat="document", zh="PDF 转 Word", en="PDF to Word", zh_desc="在线把 PDF 转成可编辑的 Word(.docx)。", en_desc="Convert PDF to editable Word (.docx) online."),
 dict(slug="txt-to-pdf", cat="document", zh="文本转 PDF", en="TXT to PDF", zh_desc="在线把文本(.txt)转成 PDF。", en_desc="Convert text (.txt) to PDF online."),
 dict(slug="pdf-to-txt", cat="document", zh="PDF 转文本", en="PDF to TXT", zh_desc="在线把 PDF 提取为纯文本。", en_desc="Extract text from PDF online."),
]
TOOLS += TOOLS_EXTRA + TOOLS_EXTRA2 + TOOLS_EXTRA3 + FORM_TOOLS
ICONS.update(ICONS_EXTRA)
ICONS.update(ICONS_EXTRA2)
ICONS.update(ICONS_EXTRA3)
ICONS.update({"word-to-pdf":"📄", "docx-to-pdf":"📄", "pdf-to-word":"📝", "pdf-to-docx":"📝", "txt-to-pdf":"📃", "pdf-to-txt":"📄"})
TOOL_JS.update(JS_EXTRA)
TOOL_JS.update(JS_EXTRA2)
TOOL_JS.update(JS_EXTRA3)
CONTROLS.update(CONTROLS_EXTRA)
CONTROLS.update(CONTROLS_EXTRA2)
CONTROLS.update(CONTROLS_EXTRA3)

def page(title, desc, canonical, hlang_zh, hlang_en, body, lang):
    paypal_btn = ('<img src="%s/img/paypal-qr-v2.jpg" class="qr" alt="PayPal 二维码"><div>PayPal 扫码支付</div>' % BASE) if PAYPAL else '<span class="btn disabled">PayPal 暂未开通</span>'
    return """<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="zh-CN" href="{hl_zh}">
  <link rel="alternate" hreflang="en" href="{hl_en}">
  <link rel="alternate" hreflang="x-default" href="{hl_en}">
  <link rel="icon" href="{base}/favicon.svg" type="image/svg+xml">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{canonical}">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{desc}">
  {baidu_meta}
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;700;800&family=Sora:wght@600;700;800&display=swap" rel="stylesheet">
  <style>{css}</style>
  <script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebSite","name":"952121 Tools","url":"{base}"}}</script>
</head>
<body>
  <header><a class="logo" href="{base}/">952121 Tools</a><nav><a href="{hl_zh}">中文</a> | <a href="{hl_en}">EN</a></nav></header>
  <main>{body}</main>
  <section class="donate">
    <h3>打赏支持 / Support</h3>
    <p>如果对你有帮助，欢迎打赏支持（国内支付宝 / 海外 PayPal）。</p>
    <div class="donate-btns" id="donate">
      <div class="pay alipay"><img src="{base}/img/alipay-qr-v2.jpg" alt="支付宝收款码" class="qr"><div>支付宝扫一扫</div></div>
      <div class="pay paypal">{paypal_btn}</div>
    </div>
  </section>
  <footer><p>Free online tools. <a href="{base}/privacy">Privacy</a> · <a href="{base}/terms">Terms</a> · <a href="{base}/about">About</a></p></footer>
  {geo_js}
</body>
</html>""".format(title=title, desc=desc, canonical=canonical, hl_zh=hlang_zh, hl_en=hlang_en,
                 baidu_meta=BAIDU_META, css=CSS, base=BASE, lang=lang, body=body, paypal_btn=paypal_btn, geo_js=GEO_JS)

def tool_page(t):
    if t["slug"] in FORM_SPEC:
        to = FORM_SPEC[t["slug"]]
        body = """<div class="wrap">
<h1>%s</h1><p>%s</p>
<div class="box">
<form action="{base}/convert" method="post" enctype="multipart/form-data">
<label>选择文件（最大 20MB）</label><input type="file" name="file" required>
<input type="hidden" name="to" value="%s">
<button type="submit">转换并下载</button>
</form>
<p style="color:#6d6d7c;font-size:13px;margin-top:10px">文件由服务器处理，转换后立即下载。支持最大 20MB。</p>
</div>
<section class="faq"><h2>关于 %s 的常见问题</h2>
<details><summary>%s 免费吗？</summary>完全免费，无需注册。</details>
<details><summary>文件会上传保存吗？</summary>只做临时转换，转换后立即返回结果并删除，不保存你的文件。</details>
<details><summary>支持多大的文件？</summary>最大 20MB，超出会提示。</details>
</section>
</div>""" % (t["zh"], t["zh_desc"], to, t["zh"], t["zh"])
        return body
    zc = "{base}/zh/{slug}".format(base=BASE, slug=t["slug"])
    ec = "{base}/en/{slug}".format(base=BASE, slug=t["slug"])
    name = t["zh"]; enname = t["en"]; desc = t["zh_desc"]; controls = CONTROLS.get(t["slug"],""); js = TOOL_JS.get(t["slug"],"")
    howto = '<section class="howto"><h2>如何使用 %s</h2><p>%s 是一款 %s。使用非常简单：在输入区填写或粘贴内容，点击“执行”，结果会立刻显示在下方。全程在浏览器本地运行，无需注册、快速且隐私安全。</p></section>' % (name, name, enname)
    faq = ('<section class="faq"><h2>关于 %s 的常见问题</h2>'
           '<details><summary>%s 免费吗？</summary>完全免费，无需注册或登录，不限次数。</details>'
           '<details><summary>数据会上传到服务器吗？</summary>不会，所有处理都在你的浏览器本地完成，数据不会离开设备。</details>'
           '<details><summary>在手机上能用吗？</summary>可以，本工具已适配移动端，手机浏览器可直接使用。</details>'
           '<details><summary>%s 有什么用途？</summary>%s：%s</details>'
           '</section>') % (name, name, enname, enname, desc)
    body = '<div class="wrap"><h1>%s</h1><p>%s</p><div class="box">%s<pre id="out"></pre><button onclick="run()">执行</button></div>%s%s<script>function run(){%s}</script></div>' % (name, desc, controls, howto, faq, js)
    return body

def render_lang_index(langcode):
    cards = []
    for cat in ["document","image","dev","converter","design","text","generator","math","date","security"]:
        items=[x for x in TOOLS if x["cat"]==cat]
        if not items: continue
        cards.append('<h2 class="cat">%s</h2><div class="grid">' % CATS[cat])
        for t in items:
            url = "{base}/zh/{slug}/" if langcode=="zh" else "{base}/en/{slug}/"
            name = t["zh"] if langcode=="zh" else t["en"]
            desc = t["zh_desc"] if langcode=="zh" else t["en_desc"]
            cards.append('<a class="card" href="%s"><div class="ico">%s</div><h3>%s</h3><p>%s</p></a>' % (url.format(base=BASE,slug=t["slug"]), ICONS.get(t["slug"],"🛠"), name, desc))
        cards.append("</div>")
    body='<div class="hero"><span class="eyebrow">'+('免费在线工具 · 无需注册' if langcode=="zh" else 'Free online tools · No signup')+'</span></div>' + "\n".join(cards)
    if langcode=="zh":
        return page("在线免费工具站 - 952121 Tools", "免费在线图片处理、Word/PDF 转换、生成器、转换器等工具，全部浏览器本地运行，隐私安全。", BASE+"/zh/", BASE+"/zh/", BASE+"/en/", body, "zh-CN")
    return page("Free Online Tools - 952121 Tools", "Free online image tools, Word/PDF converters, generators, and utilities. All run locally in your browser.", BASE+"/en/", BASE+"/zh/", BASE+"/en/", body, "en")

def render_homepage():
    cards = []
    idx = 0
    feat = ["word-to-pdf","pdf-to-word","image-compressor","image-converter","image-resizer","image-rotate"]
    feat_items=[x for x in TOOLS if x["slug"] in feat]
    if feat_items:
        cards.append('<div class="feat"><h2 class="cat">🔥 热门 · 图片 & 文档处理</h2><div class="grid">')
        for t in feat_items:
            cards.append('<a class="card feat" href="{base}/zh/{slug}/"><div class="ico">{ico}</div><h3>{z}</h3><p>{d}</p></a>'.format(base=BASE,slug=t["slug"],ico=ICONS.get(t["slug"],"🔥"),z=t["zh"],d=t["zh_desc"]))
        cards.append("</div></div>")
    for cat in ["document","image","dev","converter","design","text","generator","math","date","security"]:
        items=[x for x in TOOLS if x["cat"]==cat]
        if not items: continue
        cards.append('<h2 class="cat">%s</h2><div class="grid">' % CATS[cat])
        for t in items:
            if t["slug"] in feat: continue
            cards.append('<a class="card" href="{base}/zh/{slug}/" style="animation-delay:{dl}ms"><div class="ico">{ico}</div><h3>{z}</h3><p>{d}</p></a>'.format(base=BASE,slug=t["slug"],ico=ICONS.get(t["slug"],"🛠"),z=t["zh"],d=t["zh_desc"],dl=(idx%12)*45))
            idx+=1
        cards.append("</div>")
    body='<div class="hero"><span class="eyebrow">免费在线工具 · 无需注册</span><h1>一个<em>工具箱</em>，搞定日常小任务</h1><p>图片处理、Word/PDF 转换、生成器、转换器……全部免费，本地运行，隐私安全。</p></div>' + "\n".join(cards)
    return page("在线免费工具站 - 952121 Tools", "免费在线图片处理、Word/PDF 转换、生成器、转换器等工具，全部浏览器本地运行，隐私安全。",
                BASE, BASE+"/zh/", BASE+"/en/", body, "zh-CN")

def render_compliance(slug, zh, en, desc):
    canon = "{base}/{slug}/".format(base=BASE, slug=slug)
    body = '<div class="wrap"><h1>{e}</h1><p style="line-height:1.8">{d}</p></div>'.format(e=en, d=en)
    return page(zh + " - 952121 Tools", en, canon, canon, canon, body, "zh-CN")

def main():
    os.makedirs(PUB, exist_ok=True)
    urls = [BASE + "/"]
    open(os.path.join(PUB,"index.html"),"w",encoding="utf-8").write(render_homepage())
    for slug,(zh,en,desc) in COMPLIANCE.items():
        d=os.path.join(PUB,slug); os.makedirs(d,exist_ok=True)
        open(os.path.join(d,"index.html"),"w",encoding="utf-8").write(render_compliance(slug,zh,en,desc))
        urls.append(BASE + "/" + slug + "/")
    for dirname, langattr in [("zh","zh-CN"),("en","en")]:
        open(os.path.join(PUB, dirname, "index.html"),"w",encoding="utf-8").write(render_lang_index(dirname))
        urls.append(BASE + "/" + dirname + "/")
    for t in TOOLS:
        for dirname,langattr in [("zh","zh-CN"),("en","en")]:
            d=os.path.join(PUB,dirname,t["slug"]); os.makedirs(d,exist_ok=True)
            zc="{base}/zh/{slug}".format(base=BASE,slug=t["slug"]); ec="{base}/en/{slug}".format(base=BASE,slug=t["slug"])
            title=t["zh"] if langattr=="zh-CN" else t["en"]
            desc=t["zh_desc"] if langattr=="zh-CN" else t["en_desc"]
            canon=zc if langattr=="zh-CN" else ec
            open(os.path.join(d,"index.html"),"w",encoding="utf-8").write(
                page(title+" - 952121 Tools", desc, canon, zc, ec, tool_page(t), langattr))
            urls.append(canon)
    sm=['<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls: sm.append("<url><loc>%s</loc></url>" % u)
    sm.append("</urlset>")
    open(os.path.join(PUB,"sitemap.xml"),"w",encoding="utf-8").write("\n".join(sm))
    open(os.path.join(PUB,"robots.txt"),"w",encoding="utf-8").write("User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % BASE)
    print("generated urls:", len(urls))

if __name__ == "__main__":
    main()
