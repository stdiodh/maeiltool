#!/bin/bash
# maeiltool.com 을 기존 Cloudflare 터널에 붙여 공개합니다 (한 번만 실행).
# 하는 일: config.yml 백업 → 매일툴 주소 2개 추가 → DNS 연결 → 터널 재시작(몇 초 끊김)
set -euo pipefail
TUNNEL="${TUNNEL:?터널 ID를 TUNNEL 환경 변수로 넘기세요}"
AGENT="${CLOUDFLARED_AGENT:?cloudflared launchd 라벨을 CLOUDFLARED_AGENT로 넘기세요}"
CFG="$HOME/.cloudflared/config.yml"

if grep -q "maeiltool.com" "$CFG"; then
  echo "이미 추가되어 있습니다."
else
  cp "$CFG" "$CFG.bak-$(date +%Y%m%d%H%M)"
  python3 - "$CFG" <<'EOF'
import sys
p = sys.argv[1]; s = open(p).read()
s = s.replace("  - service: http_status:404",
              "  # 매일툴\n  - hostname: maeiltool.com\n    service: http://127.0.0.1:8090\n"
              "  - hostname: www.maeiltool.com\n    service: http://127.0.0.1:8090\n"
              "  - service: http_status:404")
open(p, "w").write(s)
EOF
fi
cloudflared tunnel ingress validate
# DNS는 Cloudflare 대시보드에서 직접: maeiltool.com 영역에 CNAME @, www → $TUNNEL.cfargotunnel.com (프록시 켬)
# (route dns 명령은 cert.pem이 stdiodh.cloud 영역용이라 잘못된 곳에 기록을 만듦)
launchctl kickstart -k "gui/$(id -u)/$AGENT"
echo "완료. 1~2분 뒤 https://maeiltool.com 을 열어 보세요."
