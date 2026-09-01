#!/bin/bash
# 952121 站点监控：健康 + 资源，异常推飞书告警 webhook
HOOK="https://open.feishu.cn/open-apis/bot/v2/hook/b78b1a4b-3840-4600-a55a-4fbab678851d"
HEALTH=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 http://127.0.0.1:8000/health 2>/dev/null)
DISK=$(df / | awk 'NR==2{print $5}' | tr -d '%')
MEM=$(free | awk '/Mem/{printf "%.0f", $3/$2*100}')
MSG=""
[ "$HEALTH" != "200" ] && MSG="🚨 952121 API down health=$HEALTH"
[ "$DISK" -gt 90 ] && MSG="${MSG} disk=${DISK}%"
[ "$MEM" -gt 90 ] && MSG="${MSG} mem=${MEM}%"
if [ -n "$MSG" ]; then
  curl -s -X POST "$HOOK" -H "Content-Type: application/json" -d "{\"msg_type\":\"text\",\"content\":{\"text\":\"952121 告警: $MSG\"}}" >/dev/null
fi
