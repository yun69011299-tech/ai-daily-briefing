# AI 行业日报自动生成与推送系统

> 每日自动聚合 AI 行业关键新闻、技术突破、产品发布与学术进展，生成精美 HTML 日报，并推送到微信。

## 功能概览

- **自动生成 HTML 日报**：移动端适配、分类标签、区域标签（国内/国际）、信源类型标签
- **7 大内容分类**：技术突破、产品发布、行业动态、学术进展、资本融资、GitHub 热门、视频平台
- **国内外信源平衡**：国内（新华社、科技日报、36氪、腾讯新闻等）与国际（TechCrunch、Bloomberg、Reuters、The Verge 等）各约 50%
- **历史归档查询**：支持按日期、分类、关键词筛选往期日报
- **微信 ClawBot 推送**：文本摘要 + 完整 HTML 文件，通过腾讯 iLink 接口直接推送到微信

## 项目结构

```
.
├── ai-daily/
│   ├── generate_daily.py      # 日报生成器（Python）— 核心脚本
│   ├── push_to_clawbot.js     # 微信 ClawBot 推送脚本（Node.js）— 文本 + 文件
│   ├── wechat_send.py         # 微信桌面端自动化脚本（pywinauto，备用方案）
│   ├── daily_push.txt         # 每日推送文本摘要（运行时生成，已 gitignore）
│   ├── reports/               # 生成的 HTML 日报
│   │   └── 2026-07-22.html    # 示例日报
│   ├── archive/
│   │   └── index.html         # 历史归档查询页
│   └── data/
│       └── reports-index.json  # 机器可读日报索引
├── .gitignore
├── LICENSE
└── README.md
```

## 快速开始

### 环境要求

- **Python 3.10+**（运行日报生成器）
- **Node.js 18+**（运行 ClawBot 推送脚本，需原生 `fetch` 和 `crypto` 支持）

### 1. 生成日报

编辑 `ai-daily/generate_daily.py` 中的 `REPORT_DATE` 和 `NEWS_DATA`，然后运行：

```bash
python ai-daily/generate_daily.py
```

输出：
- `ai-daily/reports/<日期>.html` — 当日 HTML 日报
- `ai-daily/data/reports-index.json` — 更新索引
- `ai-daily/archive/index.html` — 重建归档页

### 2. 推送到微信 ClawBot

#### 前置条件

推送脚本通过腾讯 iLink 接口调用微信 ClawBot，需要 WorkBuddy 中已配置 `weixinClawBot` 通道（凭证存储在 `~/.workbuddy/settings.json`）。

> 如果不使用 WorkBuddy，也可以手动填入 `botToken`、`userId`、`baseUrl` 到脚本中。

#### 发送文本摘要

```bash
node ai-daily/push_to_clawbot.js --file ai-daily/daily_push.txt
```

#### 发送文本 + HTML 文件

```bash
node ai-daily/push_to_clawbot.js --file ai-daily/daily_push.txt --attach ai-daily/reports/2026-07-22.html
```

#### 仅发送文件

```bash
node ai-daily/push_to_clawbot.js --attach ai-daily/reports/2026-07-22.html
```

#### 发送简短文本

```bash
node ai-daily/push_to_clawbot.js "这是一条测试消息"
```

### 3. 配置定时任务（可选）

可使用 crontab（Linux/macOS）或任务计划程序（Windows）实现每日自动执行：

```bash
# 每天早上 9:00 生成日报并推送
0 9 * * * cd /path/to/ai-daily && python generate_daily.py && node push_to_clawbot.js --file daily_push.txt --attach reports/$(date +%Y-%m-%d).html
```

## 新闻数据格式

在 `generate_daily.py` 的 `NEWS_DATA` 列表中，每条新闻包含以下字段：

| 字段 | 必填 | 说明 |
|------|------|------|
| `cat` | 是 | 分类：`tech` / `product` / `industry` / `academic` / `capital` / `github` / `video` |
| `title` | 是 | 事件标题 |
| `desc` | 是 | 简要描述 |
| `source` | 是 | 信源名称 |
| `url` | 是 | 原文链接 |
| `region` | 否 | `domestic`（国内）或 `international`（国际） |
| `source_type` | 否 | `official` / `media` / `academic` / `platform` / `github` / `video` |
| `hot` | 否 | `true` 标记为头条 |
| `lang` | GitHub 专用 | 编程语言 |
| `stars` | GitHub 专用 | Star 数 |
| `platform` | 视频专用 | 平台名称（B站/抖音/YouTube） |
| `views` | 视频专用 | 播放量 |

## 微信 ClawBot 推送原理

`push_to_clawbot.js` 通过逆向腾讯 iLink 接口实现推送，完整链路如下：

1. **文本消息**：`POST /ilink/bot/sendmessage`，`item_list` 使用 `type:1, text_item`
2. **文件消息**（三步）：
   - `POST /ilink/bot/getuploadurl` — 获取 CDN 上传地址
   - AES-128-ECB 加密文件 → `POST https://novac2c.cdn.weixin.qq.com/c2c/upload` — 上传到微信 CDN
   - `POST /ilink/bot/sendmessage`，`item_list` 使用 `type:4, file_item` — 发送文件消息

> **注意**：微信客服消息有 48 小时主动推送窗口限制。若推送返回 `ret:-2, errmsg:"prepare failed"`，需先在微信中给 ClawBot 发一条消息激活窗口。

## 技术栈

| 组件 | 技术 |
|------|------|
| 日报生成 | Python 3 + 纯 HTML/CSS/JS（无框架依赖） |
| 微信推送 | Node.js + 腾讯 iLink API + AES-128-ECB |
| 桌面端自动化（备用） | Python + pywinauto |

## 日报效果

生成的 HTML 日报具有以下特性：
- 渐变色头部 + 统计面板（总数、头条、领域数）
- 国内外来源比例可视化条
- 分类标签页切换（sticky 定位）
- 卡片式新闻列表，hover 微动效
- GitHub 项目卡片（语言标签 + Star 数）
- 视频内容卡片（平台标签 + 播放量）
- 信源覆盖面板
- 移动端完整适配

## 许可证

[MIT License](LICENSE) — 可自由使用、修改、分发。
