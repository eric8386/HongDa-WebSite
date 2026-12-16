#!/bin/sh
# 產生新版本號、重新產生全站頁面，build 成功後才寫入 version.json（每次更新 commit 前執行）
set -e
cd "$(git rev-parse --show-toplevel)"
V="$(TZ=Asia/Taipei date +%Y.%m.%d-%H%M)"
# 同一分鐘內再次更新時加上秒數，確保每次版本號都不同
grep -q "\"$V\"" version.json 2>/dev/null && V="$(TZ=Asia/Taipei date +%Y.%m.%d-%H%M%S)"
# 版本號以環境變數傳給 build.py；build 失敗時 set -e 會中止，version.json 維持舊值
HD_VERSION="$V" python3 tools/build.py
printf '{"version":"%s"}\n' "$V" > version.json
git add -A
echo "網站版本：$V"
