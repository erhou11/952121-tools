# 952121 Tools · 免费在线工具箱

一个免费的在线工具站，中英双语，全部工具浏览器本地运行，隐私安全。

**网址**：https://www.952121.xyz

## 功能
- 100+ 免费在线工具，覆盖：图片处理、Word/PDF 互转、开发、文本、生成器、转换器、数学、日期、安全、设计等 10 大分类。
- 纯前端实现，数据不上传服务器（图片、文档转换除外，走后端 LibreOffice 真转换）。
- 中英双语，响应式，适配移动端。

## 技术
- 静态站点生成器 `build.py` + 模块化工具库（tools_extra*.py）
- nginx + FastAPI 后端（/api、/geo、/health、/convert）
- Cloudflare 代理，自建监控告警
- 打赏：支付宝（国内）/ PayPal（海外），按地区默认

## 开发
```bash
python build.py   # 生成静态页到 public/
```
