# Subconverter Web Panel

一个增强版的 [subconverter](https://github.com/tindy2013/subconverter) 订阅转换面板，提供可视化的规则管理和文件元数据追踪功能。

## 功能特性

- **订阅转换**：支持 Clash、Surge、sing-box、Quantumult 等多种格式
- **模板管理**：自定义代理规则模板，支持分组策略
- **规则文件管理**：
  - 显示文件大小、修改时间、SHA256 哈希
  - 一键下载规则文件
  - 目录路径可复制
- **本地规则缓存**：支持从 jsDelivr CDN 下载规则，避免网络依赖
- **AI 服务分组**：内置 ChatGPT、Claude、Gemini、Cursor 专用规则

## 快速开始

### 前置要求

- Docker & Docker Compose
- Git

### 部署步骤

1. 克隆仓库
```bash
git clone https://github.com/yourusername/subconverter-panel.git
cd subconverter-panel
```

2. 下载规则文件
```bash
chmod +x update_rules.sh
./update_rules.sh
```

3. 启动服务
```bash
docker compose up -d
```

4. 访问面板
- Web 面板：http://localhost:58080
- API 服务：http://localhost:58081
- Subconverter：http://localhost:25500

## 项目结构

```
.
├── api/                    # Flask API 后端
│   ├── app.py             # API 应用代码
│   ├── Dockerfile         # API 容器构建
│   └── requirements.txt   # Python 依赖
├── rules/                  # 规则文件目录
│   ├── AI-*.list          # AI 服务规则
│   ├── Developer.list     # 开发工具规则
│   └── ...
├── templates/              # 转换模板
│   ├── Claude-Full-Clash.ini
│   └── ...
├── web/                    # 前端文件
│   └── index.html
├── docker-compose.yml      # Docker 编排
├── update_rules.sh         # 规则更新脚本
└── README.md
```

## 配置说明

### 代理配置（可选）

如果需要通过代理下载远程规则，编辑 `docker-compose.yml`：

```yaml
environment:
  - HTTP_PROXY=http://user:password@proxy-host:port
  - HTTPS_PROXY=http://user:password@proxy-host:port
  - NO_PROXY=localhost,127.0.0.1,192.168.0.0/16
```

### 自定义模板

1. 在 `templates/` 目录创建 `.ini` 文件
2. 参考 `Claude-Full-Clash.ini` 格式编写规则
3. 重启服务后在面板中选择新模板

### 更新规则文件

```bash
./update_rules.sh
```

脚本会从 jsDelivr CDN 下载最新的 ACL4SSR 规则。

## API 端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/health` | GET | 健康检查 |
| `/api/config-files` | GET | 列出模板文件及元数据 |
| `/api/rules-files` | GET | 列出规则文件及元数据 |
| `/api/config-files/download?name=xxx` | GET | 下载模板文件 |
| `/api/rules-files/download?name=xxx` | GET | 下载规则文件 |

## 端口说明

| 端口 | 服务 |
|------|------|
| 25500 | subconverter 订阅转换 |
| 58080 | Web 面板 (nginx) |
| 58081 | 文件管理 API (Flask) |

## 内置规则分组

### AI 服务
- `AI-ChatGPT` - OpenAI 相关服务
- `AI-Claude` - Anthropic Claude
- `AI-Gemini` - Google Gemini
- `AI-Cursor` - Cursor IDE

### 其他分组
- `Developer` - GitHub、Docker、NPM 等开发工具
- `Social` - Discord、Twitter、Reddit
- `Gaming-Global` - 国际游戏平台
- `Gaming-CN` - 国内游戏服务
- `US-FINANCE` - 美国金融服务

## 常见问题

### Q: 规则文件下载失败？

A: 脚本默认使用 jsDelivr CDN，如果失败会尝试 ghproxy。确保网络可以访问这些服务。

### Q: 如何添加自定义规则？

A: 在 `rules/` 目录创建 `.list` 文件，然后在模板中引用：
```ini
ruleset=YourGroup,rules/your-rules.list
```

### Q: 复制按钮不工作？

A: 确保使用的是最新版本。HTTP 页面下使用兼容方式复制。

## License

MIT License

## 致谢

- [tindy2013/subconverter](https://github.com/tindy2013/subconverter)
- [ACL4SSR/ACL4SSR](https://github.com/ACL4SSR/ACL4SSR)
