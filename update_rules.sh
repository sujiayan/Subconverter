#!/bin/bash
# 规则文件更新脚本
# 使用 jsDelivr CDN 下载，失败则尝试 ghproxy
# 用法: ./update_rules.sh

set -e

RULES_DIR="$(dirname "$0")/rules"
BASE_URL="https://cdn.jsdelivr.net/gh/ACL4SSR/ACL4SSR@master/Clash"
BACKUP_URL="https://ghproxy.com/https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

mkdir -p "$RULES_DIR"

download_rule() {
    local filename=$1
    local subpath=$2
    local target="$RULES_DIR/$filename"
    
    echo -n "下载 $filename ... "
    
    # 尝试 jsDelivr
    if curl -fsSL "$BASE_URL/$subpath" -o "$target" 2>/dev/null; then
        echo -e "${GREEN}OK (jsDelivr)${NC}"
        return 0
    fi
    
    # 尝试 ghproxy
    if curl -fsSL "$BACKUP_URL/$subpath" -o "$target" 2>/dev/null; then
        echo -e "${YELLOW}OK (ghproxy)${NC}"
        return 0
    fi
    
    echo -e "${RED}FAILED${NC}"
    return 1
}

echo "=========================================="
echo "开始更新规则文件..."
echo "目标目录: $RULES_DIR"
echo "=========================================="

# ACL4SSR 规则列表
# 格式: 本地文件名 远程子路径

# Ad blocking
download_rule "BanAD.list" "BanAD.list"
download_rule "BanProgramAD.list" "BanProgramAD.list"

# Streaming
download_rule "Netflix.list" "Ruleset/Netflix.list"
download_rule "YouTube.list" "Ruleset/YouTube.list"
download_rule "Spotify.list" "Ruleset/Spotify.list"
download_rule "Bahamut.list" "Ruleset/Bahamut.list"
download_rule "ChinaMedia.list" "ChinaMedia.list"
download_rule "ProxyMedia.list" "ProxyMedia.list"

# Communication
download_rule "Telegram.list" "Ruleset/Telegram.list"

# Tech companies
download_rule "Google.list" "Ruleset/Google.list"
download_rule "GoogleFCM.list" "Ruleset/GoogleFCM.list"
download_rule "Microsoft.list" "Ruleset/Microsoft.list"
download_rule "OneDrive.list" "Ruleset/OneDrive.list"
download_rule "Apple.list" "Ruleset/Apple.list"

# Gaming
download_rule "Epic.list" "Ruleset/Epic.list"
download_rule "Sony.list" "Ruleset/Sony.list"
download_rule "Steam.list" "Ruleset/Steam.list"
download_rule "Nintendo.list" "Ruleset/Nintendo.list"

# Music
download_rule "NetEaseMusic.list" "Ruleset/NetEaseMusic.list"

# Direct (China)
download_rule "LocalAreaNetwork.list" "LocalAreaNetwork.list"
download_rule "UnBan.list" "UnBan.list"
download_rule "ChinaDomain.list" "ChinaDomain.list"
download_rule "ChinaCompanyIp.list" "ChinaCompanyIp.list"

# Clash base config
download_rule "GeneralClashConfig.yml" "GeneralClashConfig.yml"

echo "=========================================="
echo "规则更新完成!"
echo "文件列表:"
ls -la "$RULES_DIR"/*.list 2>/dev/null | wc -l
echo "个规则文件"
echo "=========================================="
