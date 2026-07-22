# -*- coding: utf-8 -*-
"""
AI 行业日报自动生成器 v2.0
- 生成精美 HTML 日报（移动端适配）
- 7 大分类 + 区域标签（国内/国际）+ 信源类型标签
- 国内外来源比例统计与展示
- GitHub 热门项目、视频平台动态
- 维护归档索引 + 重建可查询归档页

用法: python generate_daily.py
"""
import json, os, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
REPORTS_DIR = os.path.join(BASE, "reports")
ARCHIVE_DIR = os.path.join(BASE, "archive")
DATA_DIR = os.path.join(BASE, "data")
INDEX_JSON = os.path.join(DATA_DIR, "reports-index.json")
for d in [REPORTS_DIR, ARCHIVE_DIR, DATA_DIR]:
    os.makedirs(d, exist_ok=True)

# =========================== 元数据 ===========================
CATEGORIES = {
    "tech":     {"label": "技术突破",    "color": "#6366f1", "icon": "🔬"},
    "product":  {"label": "产品发布",    "color": "#0ea5e9", "icon": "🚀"},
    "industry": {"label": "行业动态",    "color": "#f59e0b", "icon": "🌐"},
    "academic": {"label": "学术进展",    "color": "#10b981", "icon": "🎓"},
    "capital":  {"label": "资本融资",    "color": "#ec4899", "icon": "💰"},
    "github":   {"label": "GitHub 热门", "color": "#161b22", "icon": "🐙"},
    "video":    {"label": "视频平台",    "color": "#ef4444", "icon": "▶️"},
}

REGION_LABEL = {"domestic": "🇨🇳 国内", "international": "🌍 国际"}

REPORT_DATE = "2026-07-22"
REPORT_TITLE = "AI 行业日报"

# 信源可信度说明（页脚展示）
SOURCE_NOTE = (
    "信源覆盖：人民日报 · 新华社 · 科技日报 · 中国青年报 · 36氪 · 腾讯新闻 · TechCrunch · "
    "Bloomberg · Reuters · The Verge · Wired · MIT Tech Review · GitHub Trending · "
    "B站 · 抖音 · YouTube · arXiv · Google DeepMind · NVIDIA 官方博客"
)

# =========================== 新闻数据 ===========================
# 每项必填: cat, title, desc, source, url
# 选填: hot (bool), region ("domestic"|"international"), source_type ("media"|"platform"|"github"|"video"|"academic"|"official")
# github额外: lang, stars.  video额外: platform, views

NEWS_DATA = [
    # ---------------------- 产品发布 (product) ----------------------
    {
        "cat": "product", "region": "international", "source_type": "official",
        "title": "谷歌发布 Gemini 3.6 Flash 等三款新模型，加码智能体与网络安全",
        "desc": "谷歌推出 Gemini 3.6 Flash（输出价降约17%，内置 Computer Use）、Gemini 3.5 Flash-Lite（$0.30/$2.50 每百万 token）及面向网络安全的 Flash Cyber。同期启动 Gemini 4「迄今最雄心勃勃的预训练工作」，旗舰 3.5 Pro 仍处于测试阶段。",
        "source": "Google · The Verge · TechCrunch", "hot": True,
        "url": "https://techcrunch.com/category/artificial-intelligence/?q=gemini"
    },
    {
        "cat": "product", "region": "international", "source_type": "official",
        "title": "Meta 发布 Muse Spark 1.1，扎克伯格三年首度发帖力推",
        "desc": "主打智能体与编程，MCP Atlas / JobBench / Humanity's Last Exam 等基准均登顶，100 万 token 上下文 + 跨端 Computer Use。支持桌面/浏览器/移动端三端，定价 $1.25/$4.25 每百万 token，目前闭源。",
        "source": "Meta · Reuters · 36氪", "hot": True,
        "url": "https://36kr.com/p/3889553810504194"
    },
    {
        "cat": "product", "region": "international", "source_type": "media",
        "title": "OpenAI 推出 GPT-Live：全双工实时语音模型",
        "desc": "支持听与说同时进行、自然打断、语气词反馈（」嗯」」好的」）示意倾听，并可等待用户思考停顿。从根本上改变人机语音交互范式，从轮流对话进入真正对话时代。",
        "source": "OpenAI · Dev.to", "hot": False,
        "url": "https://dev.to/hiroki-ii-ai/ai-daily-digest-july-22-2026-muse-spark-11-enters-coding-wars-nvidia-vera-rubin-goes-mass-5co4"
    },
    {
        "cat": "product", "region": "domestic", "source_type": "platform",
        "title": "腾讯混元 Hy3 大模型正式发布",
        "desc": "MoE 架构，总参数 2950 亿，每次推理激活 210 亿，支持 256K 上下文与」快慢思考融合」。从基础设施重建到正式版仅半年，完成底层重构到产品反哺全链路验证。",
        "source": "腾讯云 · 腾讯新闻", "hot": False,
        "url": "https://so.html5.qq.com/page/real/search_news?docid=70000021_0776a6026f277952"
    },
    {
        "cat": "product", "region": "domestic", "source_type": "media",
        "title": "月之暗面 Kimi K3 发布，开源权重逼近前沿",
        "desc": "2.8 万亿参数拟开放权重模型，Arena 前端代码盲测以 1679 分超越 Fable 5 登顶；长上下文推理（最高 100 万 token）与多语言代码生成突出。被市场视为本轮大模型」无限战争」的导火索。",
        "source": "月之暗面 · 腾讯新闻", "hot": True,
        "url": "https://new.qq.com/rain/a/20260722A04J4Z00?refer=cp_1009"
    },
    {
        "cat": "product", "region": "international", "source_type": "media",
        "title": "OpenAI 首款硬件曝光：可移动的无屏智能音箱",
        "desc": "据 TechCrunch 报道，OpenAI 首款硬件设备是一个能够移动的无屏音箱（screenless speaker），标志着其从软件服务向硬件领域的战略延伸。",
        "source": "TechCrunch", "hot": False,
        "url": "https://techcrunch.com/category/artificial-intelligence/"
    },
    # ---------------------- 技术突破 (tech) ----------------------
    {
        "cat": "tech", "region": "international", "source_type": "official",
        "title": "英伟达 Vera CPU 详解：首款自研核心，专为智能体 AI 优化",
        "desc": "88 核 Olympus 架构、176 线程，已交付 OpenAI / Anthropic / SpaceX 等客户。在智能体任务中较传统 x86 服务器 CPU 性能提升约 50%，单颗均价约 $5000，今年出货预计约 130 万颗。同时英伟达还在囤积美国全境暗光纤，构建 7.6 Pb/s 私有光纤骨干网。",
        "source": "NVIDIA · Bloomberg · Wolfe Research", "hot": True,
        "url": "https://www.qianjia.com/html/2026-07/22_426342.html"
    },
    {
        "cat": "tech", "region": "international", "source_type": "media",
        "title": "黄仁勋亲自辟谣 Vera Rubin 延期，确认已大规模量产",
        "desc": "针对 KeyBanc 和 SemiAnalysis 提出的散热、HBM认证及网络组件缺陷传闻，黄仁勋回应」报道不实」，称 Vera Rubin 已进入大规模量产并将很快出货。该平台承载 2026 年近 7000 亿美元 AI 资本开支预期。",
        "source": "Bloomberg · SemiAnalysis", "hot": False,
        "url": "https://dev.to/hiroki-ii-ai/ai-daily-digest-july-22-2026-muse-spark-11-enters-coding-wars-nvidia-vera-rubin-goes-mass-5co4"
    },
    {
        "cat": "tech", "region": "international", "source_type": "academic",
        "title": "谷歌 DeepMind 全新 MoR 架构：推理速度翻倍、KV 缓存减半",
        "desc": "KAIST、Mila 与 Google DeepMind 提出 Mixture-of-Recursions（MoR）递归混合架构，在 135M–1.7B 规模下划出新的帕累托前沿，推理速度提升超 2 倍、KV 缓存减半。被业内称为「Transformer 杀手」。",
        "source": "Google DeepMind · arXiv 2507.10524", "hot": True,
        "url": "https://www.163.com/dy/article/K4MKGD8M0511PEBT.html"
    },
    {
        "cat": "tech", "region": "domestic", "source_type": "academic",
        "title": "北大 PRA 解锁自回归图像生成：135M 模型反超 1.9B 基线",
        "desc": "北京大学与深势科技提出 Parallel Rollout Approximation，在 pixel-space 自回归图像生成上，135M 参数即超越十亿级模型，PRA-Large（511M）达到 FID 1.94，刷新该路线性能记录。",
        "source": "北京大学 · 深势科技 · arXiv", "hot": False,
        "url": "https://www.toutiao.com/article/7661907217615946286/"
    },
    {
        "cat": "tech", "region": "domestic", "source_type": "official",
        "title": "华为联合国地中心发布具身智能实训场样板点",
        "desc": "在 WAIC 期间，国家地方共建人形机器人创新中心与华为联合发布面向行业规模化落地的实训场，聚焦高质量数据匮乏与模型泛化不足等痛点，推动国家级标准化实训与真实场景验证融合。",
        "source": "华为 · 千家网", "hot": False,
        "url": "https://www.qianjia.com/html/2026-07/22_426342.html"
    },
    {
        "cat": "tech", "region": "international", "source_type": "media",
        "title": "英伟达中国市场份额从 95% 暴跌至 8%",
        "desc": "受美国出口管制与国产替代（如 14nm DF1000，520 TFLOPS BF16，全自主供应链）双重夹击，英伟达在中国 AI 芯片市场从 2023 年的 95% 跌至约 8%。黄仁勋本人承认合规限制下中国市场」基本归零」。",
        "source": "Bernstein Research · Bloomberg", "hot": False,
        "url": "https://dev.to/hiroki-ii-ai/ai-daily-digest-july-22-2026-muse-spark-11-enters-coding-wars-nvidia-vera-rubin-goes-mass-5co4"
    },
    # ---------------------- 行业动态 (industry) ----------------------
    {
        "cat": "industry", "region": "domestic", "source_type": "media",
        "title": "大模型进入」无限战争」：性能座次数周即被重写",
        "desc": "智谱、MiniMax、月之暗面、DeepSeek、阶跃星辰五家中国头部密集出招，海外 OpenAI / Anthropic / xAI 节奏同样紧张。K3 发布次日智谱跌 28%、MiniMax 跌 16%，模型参数直接牵动公司估值与融资能力，形成」性能—市值—融资—更高性能」递归。",
        "source": "腾讯新闻 · 36氪", "hot": True,
        "url": "https://new.qq.com/rain/a/20260722A04J4Z00?refer=cp_1009"
    },
    {
        "cat": "industry", "region": "international", "source_type": "media",
        "title": "韩国拟推免费国家级 AI 聊天机器人，降低对外依赖",
        "desc": "韩国宣布 2026 年推免费国产 AI 聊天机器人，成为 7 月全球政府 AI 基建第三波——此前 Current AI 设立 4 亿美元公共基金、欧盟 EPGenAI Hub 上线。将 AI 接入视为国家基础设施而非商品已成趋势。",
        "source": "AIToolsRecap · The Verge", "hot": False,
        "url": "https://aitoolsrecap.com/Blog/ai-news-july-22-2026"
    },
    {
        "cat": "industry", "region": "international", "source_type": "media",
        "title": "纳德拉内部会议罕见批评 Anthropic Fable「过度编辑性控制」",
        "desc": "微软 CEO 称 Fable 对无害请求拒绝过多」不合常理」，同时警示不应只有两家公司掌握 token 资本。微软持有 Anthropic 50 亿美元投资，此次公开摩擦凸显合作伙伴间深层张力。",
        "source": "Microsoft · TechCrunch", "hot": False,
        "url": "https://aitoolsrecap.com/Blog/ai-news-july-22-2026"
    },
    {
        "cat": "industry", "region": "international", "source_type": "media",
        "title": "Gartner：2026 年全球 AI 模型与平台支出将达 642.52 亿美元",
        "desc": "Gartner 7 月 20 日数据，终端用户在 AI 模型及平台上的支出预计同比增长 63.4%。同期 SEMI 预计全球半导体设备销售额增长 23.2% 至 1659 亿美元，2028 年将达 2295 亿美元。",
        "source": "Gartner · SEMI · 千家网", "hot": False,
        "url": "https://www.qianjia.com/html/2026-07/22_426342.html"
    },
    {
        "cat": "industry", "region": "international", "source_type": "media",
        "title": "三星成立直属 CEO 的机器人部门 RX，加速商业化",
        "desc": "三星电子设立 Robotics eXperience（RX）部门，统筹中长期战略、核心技术开发与全球业务落地。此前三星已在消费机器人领域多年布局，此举标志正式切入具身智能万亿赛道。",
        "source": "三星电子 · 千家网 · TechCrunch", "hot": False,
        "url": "https://www.qianjia.com/html/2026-07/22_426342.html"
    },
    {
        "cat": "industry", "region": "domestic", "source_type": "media",
        "title": "WAIC 2026 落幕：AI 从网络空间走向真实物理世界",
        "desc": "大会发布 DeepLink 一体化算力网、VLX 端侧流式多模态模型、SenseNova U1 Pro、中科闻歌 AI 决策体系等。华为联合发布具身智能实训场、腾讯宣布国产化算力大规模部署与 NPO 超级节点规划。机器人展示从参数比拼转向家庭、养老、陪伴等场景。",
        "source": "科技日报 · 雷锋网 · 新华社", "hot": False,
        "url": "https://www.stdaily.com/web/gdxw/2026-07/22/content_551222.html"
    },
    {
        "cat": "industry", "region": "domestic", "source_type": "official",
        "title": "阿里联合上海交大推出免费 AI 暑期通识课，面向全国中小学生",
        "desc": "阿里巴巴联合上海交通大学学生创新中心在千问 App 上线「千问 AI 创想课堂」公益课程，按年级分设《我的 AI 新朋友》《我的超级学习搭子》《智能时代创造者》三大模块，强调「在做中学」，推动 AI 通识教育下沉至基础教育阶段。",
        "source": "阿里 · 上海交大", "hot": False,
        "url": "https://www.qianjia.com/html/2026-07/22_426342.html"
    },
    {
        "cat": "tech", "region": "domestic", "source_type": "platform",
        "title": "具识智能发布全球首个具身语义智能体系统 insightOS Semantic",
        "desc": "同步发布开发者生态社区与培育计划，系统已在售货仓取货配送、拆码垛搬运、多机协同流水线、定时巡检等真实物理作业场景完成验证，标志具身智能从研发向产业化迈出关键一步。",
        "source": "具识智能 · 千家网", "hot": False,
        "url": "https://www.qianjia.com/html/2026-07/22_426342.html"
    },
    {
        "cat": "capital", "region": "domestic", "source_type": "media",
        "title": "地平线机器人预计上半年扭亏为盈，期内利润 35-40 亿元",
        "desc": "地平线机器人公告预计 2026 年上半年期内利润 35-40 亿元，去年同期亏损 52.33 亿元。此前地平线已完成港股上市，是国内智能驾驶计算方案龙头。",
        "source": "地平线机器人 · 千家网", "hot": False,
        "url": "https://www.qianjia.com/html/2026-07/22_426342.html"
    },
    # ---------------------- 学术进展 (academic) ----------------------
    {
        "cat": "academic", "region": "domestic", "source_type": "academic",
        "title": "上海交大发布科学基座大模型 Innovator 与科研智能体 SciMaster",
        "desc": "在 WAIC 分论坛发布，具备领先的科学多模态理解与推理能力，可贯穿科研」读算做」全链路，服务医药、能源、材料等领域。同期发布全球首个端侧原生稀疏大模型，可在不联网情况下提供接近云端智能水平的大模型服务。",
        "source": "上海交通大学 · 中国新闻网", "hot": False,
        "url": "https://k.sina.com.cn/article_1686546714_6486a91a02002z5me.html"
    },
    {
        "cat": "academic", "region": "international", "source_type": "academic",
        "title": "ToolAtlas：工具侧记忆框架，复用效率提升最高 24%",
        "desc": "微软等团队提出图结构 provider-side 工具记忆框架，执行验证探针构建工具能力、失败边界与跨工具组合记忆。在 MCP 基准上 pass@1 最高提升 21.61%，且可跨环境和 Agent 框架零重训迁移。",
        "source": "arXiv 2607.11126 · Microsoft Research", "hot": False,
        "url": "https://arxiv.org/abs/2607.11126"
    },
    {
        "cat": "academic", "region": "domestic", "source_type": "academic",
        "title": "UNIT：释放大语言模型在图持续学习中的潜力",
        "desc": "提出 UNIT 框架，仅在第一任务微调 LLM 桥接预训练语料与目标图任务差异，配合不确定感知锚点生成与结构汇聚建模，在多项图持续学习基准上达到 SOTA 性能。",
        "source": "arXiv 2607.10159", "hot": False,
        "url": "https://arxiv.org/abs/2607.10159"
    },
    {
        "cat": "academic", "region": "international", "source_type": "academic",
        "title": "谷歌「埃涅阿斯」AI 模型解读古拉丁铭文，断代误差仅 13 年",
        "desc": "谷歌 DeepMind 与英希科研人员合作开发生成式 AI「埃涅阿斯」，帮助历史学家解读古拉丁铭文含义与背景。在实验对比中，人类专家断代平均误差 31 年，AI 仅 13 年，90% 铭文研究可获思路启发。",
        "source": "Google DeepMind · 新华社", "hot": False,
        "url": "https://finance.sina.cn/stock/jdts/2025-08-01/detail-infimwzc9143759.d.html"
    },
    # ---------------------- 资本融资 (capital) ----------------------
    {
        "cat": "capital", "region": "domestic", "source_type": "media",
        "title": "DeepSeek 完成超 500 亿元融资，V4 灰度推送，IPO 提上日程",
        "desc": "DeepSeek 刚刚完成备受瞩目的超 500 亿融资，IPO 开始提上日程；V4 正式版已向部分用户灰度推送。同期智谱以 314 亿港元配股、MiniMax 以 160 亿港元配股加可转债融资。",
        "source": "腾讯新闻 · TechCrunch", "hot": True,
        "url": "https://new.qq.com/rain/a/20260722A04J4Z00?refer=cp_1009"
    },
    {
        "cat": "capital", "region": "domestic", "source_type": "media",
        "title": "首形科技完成数亿元 A2 轮融资，押注超仿生仿人机器人",
        "desc": "北京首形科技 2026 年 7 月完成数亿元 A2 轮融资，聚焦高端超仿生仿人机器人研发，致力于推动具身智能产业化落地，正泰电器也于近期在杭州成立智算科技公司（注册资本 1 亿）。",
        "source": "千家网 · 天眼查", "hot": False,
        "url": "https://www.qianjia.com/html/2026-07/22_426342.html"
    },
    {
        "cat": "capital", "region": "international", "source_type": "media",
        "title": "OpenAI 研究员 Miles Wang 拟创立 AI 药物发现公司，估值 20 亿美元",
        "desc": "据 TechCrunch 报道，OpenAI 研究员 Miles Wang 正洽谈创立 AI 药物发现初创公司，估值约 20 亿美元。此前 Databricks 以 1880 亿美元估值完成新一轮融资，Nous Research 寻求 15 亿美元估值融资。",
        "source": "TechCrunch", "hot": False,
        "url": "https://techcrunch.com/"
    },
    # ---------------------- GitHub 热门 (github) ----------------------
    {
        "cat": "github", "region": "international", "source_type": "github",
        "title": "Nutlope/hallmark：反 AI 味设计技能包",
        "desc": "Together AI 孵化，集成 20 套设计主题 + 57 道反 AI 套路质检关卡。接入 Claude Code / Cursor / Codex 后生成的页面将突破 LLM 出厂默认审美，两页呈现完全不同的设计 DNA。今日涨星 +3,372。",
        "source": "GitHub Trending", "hot": False,
        "url": "https://github.com/Nutlope/hallmark",
        "lang": "CSS", "stars": "10,882"
    },
    {
        "cat": "github", "region": "international", "source_type": "github",
        "title": "openinterpreter/openinterpreter：Rust 重写版自然语言编程",
        "desc": "原 Python 生态知名项目，已完全用 Rust 重写，基于 Codex 0.144.4。核心卖点：让低成本开源模型获得接近闭源模型的编程能力。Harness 系统支持在 Claude Code / Qwen Code / DeepSeek TUI 之间切换模拟层，支持 ACP 协议。今日涨星 +661。",
        "source": "GitHub Trending", "hot": False,
        "url": "https://github.com/openinterpreter/openinterpreter",
        "lang": "Rust", "stars": "65,973"
    },
    {
        "cat": "github", "region": "domestic", "source_type": "github",
        "title": "HKUDS/DeepTutor：港大数据科学实验室 AI 学习平台",
        "desc": "Agent 原生学习工作空间，集成辅导/解题/测验/研究/可视化于一体。三层记忆系统 L1-L3 可追溯每条声明到原始证据，支持飞书/微信/钉钉等 15 个 IM 频道接入。本地部署支持 Ollama / LM Studio。v1.5.1 发布后 Star 加速增长，今日涨星 +656。",
        "source": "GitHub Trending", "hot": False,
        "url": "https://github.com/HKUDS/DeepTutor",
        "lang": "Python", "stars": "26,858"
    },
    {
        "cat": "github", "region": "international", "source_type": "github",
        "title": "Graphify-Labs/graphify：把代码文件夹变成可查询知识图谱",
        "desc": "AI 编程助手技能，自动解析代码结构 / SQL schema / API 路由依赖，输出可交互知识图谱。支持 20+ AI 助手集成（Claude Code / Cursor / Codex），在代码理解细分方向上是 GitHub 最大独立项目。今日涨星 +1,107。",
        "source": "GitHub Trending", "hot": False,
        "url": "https://github.com/Graphify-Labs/graphify",
        "lang": "Python", "stars": "89,042"
    },
    {
        "cat": "github", "region": "international", "source_type": "github",
        "title": "PrismML-Eng/Bonsai：1-bit 极低位量化 LLM",
        "desc": "支持 27B / 8B / 4B / 1.7B 四尺寸，可在 iPhone 上运行。27B 版本含视觉能力，支持 OpenAI 风格工具调用与 256K 上下文。1-bit Q1_0 格式已合入 llama.cpp 主线，投机解码实验特性可将代码场景解码速度提升 1.8-2x。",
        "source": "GitHub Trending", "hot": False,
        "url": "https://github.com/PrismML-Eng/Bonsai-demo",
        "lang": "Shell", "stars": "1,515"
    },
    # ---------------------- 视频平台 (video) ----------------------
    {
        "cat": "video", "region": "domestic", "source_type": "video",
        "title": "B站 AI 科幻动画《垃圾站》播放超 850 万，《流浪地球》郭帆打卡",
        "desc": "UP 主 DiDi_OK 使用 TapNow 全流程 AI 创作（主力模型 Seedance 2.0 + 可灵），12 分钟原创短片将机械悬疑与情感叙事结合。导演郭帆在评论区留言」来新的啦」获 5000+ 赞，相声演员阎鹤祥也入坑催更。",
        "source": "B站 · AI新榜 · 腾讯新闻", "hot": False,
        "url": "https://new.qq.com/rain/a/20260721A093OP00",
        "platform": "B站", "views": "850万+"
    },
    {
        "cat": "video", "region": "domestic", "source_type": "video",
        "title": "抖音 AI 仿真人短剧《被裁掉的女孩》播放 1.9 亿",
        "desc": "AI 仿真人 IP 运营破圈：短剧女主个人抖音账号涨粉 31 万，评论区催更与二创活跃。红果短剧平台上 AI 短剧频频冲入头部阵营，角色辨识度与连贯性是技术突破关键。",
        "source": "抖音 · AI新榜 · 深度文娱", "hot": False,
        "url": "https://dy.163.com/article/L22TIG9Q053749LD.html",
        "platform": "抖音", "views": "1.9亿"
    },
    {
        "cat": "video", "region": "domestic", "source_type": "video",
        "title": "B站」build in bilibili·AI创造公开赛」5000 人参赛",
        "desc": "B站 6 月 5 日启动的 AI 创造公开赛，参赛创作者已接近 5000 人，其中非专业开发者占比超七成。代表作包括」合乎周礼翻译器」（播放超 100 万）和 3D 打印 AI 复刻父亲声音的」时空电话」。",
        "source": "中国青年报 · B站", "hot": False,
        "url": "https://www.toutiao.com/article/7663045277347086889/",
        "platform": "B站", "views": "平台级"
    },
    {
        "cat": "video", "region": "international", "source_type": "video",
        "title": "YouTube：Seedance 2.0 引爆 Tom & Jerry AI 动画复兴",
        "desc": "字节跳动 Seedance 2.0 将经典 Tom & Jerry 卡通梗变为 AI 生成类型，一句话提示词即可驱动。该项目曾是 NVIDIA / 斯坦福 / UC Berkeley 五校合作研究（测试时训练生成一分钟视频），十个月内从学术论文变为消费者应用。",
        "source": "YouTube · AtlasCloud · The Decoder", "hot": False,
        "url": "https://www.atlascloud.ai/zh/blog/guides/seedance-2.0-tom-and-jerry",
        "platform": "YouTube", "views": "全网百万级"
    },
    {
        "cat": "video", "region": "international", "source_type": "video",
        "title": "YouTube AI 教育类视频爆发：从工具推荐转向架构教学",
        "desc": "Hugging Face 推出教育型 Coding Agent「Tau」教学视频（播放 21.8 万），StatQuest 经典优化课借 AI 场景重新升温。单频道 3 天内连打 Claude Code 系列选题，受众已进入」怎么配」阶段。",
        "source": "YouTube · Hugging Face · Tech With Tim", "hot": False,
        "url": "https://neodrop.ai/es/post/SHRlb-m2iN6",
        "platform": "YouTube", "views": "21.8万+"
    },
]

# =========================== 统计 ===========================
def compute_stats():
    s = {}
    for it in NEWS_DATA:
        s[it["cat"]] = s.get(it["cat"], 0) + 1
    return s

STATS = compute_stats()
TOTAL = len(NEWS_DATA)
HOT_COUNT = sum(1 for i in NEWS_DATA if i.get("hot"))
DOMESTIC = sum(1 for i in NEWS_DATA if i.get("region") == "domestic")
INTERNATIONAL = sum(1 for i in NEWS_DATA if i.get("region") == "international")
DOM_PCT = round(DOMESTIC / TOTAL * 100)
INTL_PCT = round(INTERNATIONAL / TOTAL * 100)

# =========================== HTML 模板 ===========================
def _source_tag(it):
    """信源区域标签 + 类型标签"""
    region = it.get("region", "")
    stype = it.get("source_type", "")
    tags = []
    if region and region in REGION_LABEL:
        tags.append(f'<span class="src-tag src-region">{REGION_LABEL[region]}</span>')
    if stype:
        icon, label = "", stype
        if stype == "official": icon, label = "🏛️", "官方"
        elif stype == "media": icon, label = "📰", "媒体"
        elif stype == "academic": icon, label = "📄", "学术"
        elif stype == "platform": icon, label = "☁️", "平台"
        elif stype == "github": icon, label = "🐙", "开源"
        elif stype == "video": icon, label = "🎬", "视频"
        tags.append(f'<span class="src-tag src-type">{icon} {label}</span>')
    return "".join(tags)

def render_report_html():
    order = ["tech", "product", "industry", "academic", "capital", "github", "video"]
    tabs = []
    for key in order:
        cnt = STATS.get(key, 0)
        if cnt == 0: continue
        meta = CATEGORIES[key]
        tabs.append(
            f'<button class="tab" data-cat="{key}" onclick="filterCat(\'{key}\')">'
            f'<span class="tab-dot" style="background:{meta["color"]}"></span>'
            f'{meta["label"]}<span class="tab-cnt">{cnt}</span></button>')
    tabs_html = "\n".join(tabs)

    cards = []
    for key in order:
        meta = CATEGORIES[key]
        items = [i for i in NEWS_DATA if i["cat"] == key]
        for it in items:
            hot_badge = '<span class="hot">🔥 头条</span>' if it.get("hot") else ""
            stags = _source_tag(it)

            # GitHub 特殊卡片
            if key == "github":
                cards.append(f'''
      <article class="card card-gh" data-cat="{key}">
        <div class="card-head">
          <span class="tag" style="background:{meta['color']}">{meta['icon']} {meta['label']}</span>
          <div style="display:flex;gap:6px;align-items:center">
            <span class="gh-lang">{it.get('lang','')}</span>
            <span class="gh-star">⭐ {it.get('stars','')}</span>
            {stags}
          </div>
        </div>
        <h3 class="card-title"><a href="{it['url']}" target="_blank" rel="noopener">{it['title']}</a></h3>
        <p class="card-desc">{it['desc']}</p>
        <div class="card-foot"><span class="source">📦 {it['source']}</span><a class="link" href="{it['url']}" target="_blank" rel="noopener">GitHub →</a></div>
      </article>''')
                continue

            # 视频特殊卡片
            if key == "video":
                plat = it.get("platform", "")
                views = it.get("views", "")
                cards.append(f'''
      <article class="card card-video" data-cat="{key}">
        <div class="card-head">
          <span class="tag" style="background:{meta['color']}">{meta['icon']} {meta['label']}</span>
          <div style="display:flex;gap:6px;align-items:center">
            <span class="vid-plat">{plat}</span>
            <span class="vid-views">👁 {views}</span>
            {stags}
          </div>
        </div>
        <h3 class="card-title"><a href="{it['url']}" target="_blank" rel="noopener">{it['title']}</a></h3>
        <p class="card-desc">{it['desc']}</p>
        <div class="card-foot"><span class="source">📺 {it['source']}</span><a class="link" href="{it['url']}" target="_blank" rel="noopener">查看详情 →</a></div>
      </article>''')
                continue

            # 普通卡片
            cards.append(f'''
      <article class="card" data-cat="{key}">
        <div class="card-head">
          <span class="tag" style="background:{meta['color']}">{meta['icon']} {meta['label']}</span>
          <div style="display:flex;gap:6px;align-items:center">{stags}{hot_badge}</div>
        </div>
        <h3 class="card-title"><a href="{it['url']}" target="_blank" rel="noopener">{it['title']}</a></h3>
        <p class="card-desc">{it['desc']}</p>
        <div class="card-foot"><span class="source">📰 {it['source']}</span><a class="link" href="{it['url']}" target="_blank" rel="noopener">阅读原文 →</a></div>
      </article>''')
    cards_html = "\n".join(cards)

    today = datetime.date.fromisoformat(REPORT_DATE)
    wd = ["星期一","星期二","星期三","星期四","星期五","星期六","星期日"][today.weekday()]

    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{REPORT_TITLE} · {REPORT_DATE}</title>
<style>
  :root{{--bg:#f4f6fb;--card:#fff;--ink:#1a2233;--sub:#64748b;--line:#e8ecf3;--accent:#6366f1;}}
  *{{box-sizing:border-box;margin:0;padding:0;}}
  body{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;background:var(--bg);color:var(--ink);line-height:1.6;-webkit-font-smoothing:antialiased;padding-bottom:40px;}}
  .wrap{{max-width:780px;margin:0 auto;padding:0 16px;}}
  header{{background:linear-gradient(135deg,#4f46e5 0%,#7c3aed 55%,#0ea5e9 100%);color:#fff;padding:28px 16px 22px;text-align:center;border-radius:0 0 26px 26px;box-shadow:0 8px 30px rgba(79,70,229,.25);}}
  header .brand{{font-size:13px;letter-spacing:3px;opacity:.85;}}
  header h1{{font-size:26px;margin:6px 0 2px;font-weight:800;}}
  header .date{{font-size:14px;opacity:.92;}}
  header .meta{{display:flex;justify-content:center;gap:14px;margin-top:12px;font-size:13px;flex-wrap:wrap;}}
  header .meta b{{font-size:18px;display:block;}}
  .balance{{display:flex;align-items:center;justify-content:center;gap:8px;margin-top:12px;font-size:12px;flex-wrap:wrap;}}
  .balance .bar-wrap{{display:flex;height:8px;border-radius:4px;overflow:hidden;width:180px;gap:2px;}}
  .balance .bar-dom{{background:#ff6b6b;width:{DOM_PCT}%;transition:width .3s;}}
  .balance .bar-intl{{background:#4ecdc4;width:{INTL_PCT}%;transition:width .3s;}}
  .tabs{{display:flex;gap:7px;overflow-x:auto;padding:16px 0 6px;position:sticky;top:0;background:var(--bg);z-index:5;}}
  .tab{{flex:0 0 auto;border:1px solid var(--line);background:var(--card);color:var(--ink);padding:7px 13px;border-radius:999px;font-size:13px;cursor:pointer;display:flex;align-items:center;gap:6px;transition:all .15s;}}
  .tab.active{{background:var(--accent);color:#fff;border-color:var(--accent);}}
  .tab-dot{{width:8px;height:8px;border-radius:50%;display:inline-block;}}
  .tab-cnt{{background:rgba(0,0,0,.08);border-radius:999px;padding:0 7px;font-size:11px;}}
  .tab.active .tab-cnt{{background:rgba(255,255,255,.3);}}
  .card{{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px;margin-bottom:14px;box-shadow:0 2px 10px rgba(20,30,60,.04);transition:transform .15s,box-shadow .15s;}}
  .card:hover{{transform:translateY(-2px);box-shadow:0 8px 22px rgba(20,30,60,.09);}}
  .card-head{{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;gap:8px;flex-wrap:wrap;}}
  .tag{{color:#fff;font-size:12px;font-weight:600;padding:4px 10px;border-radius:8px;}}
  .hot{{font-size:11px;color:#e11d48;background:#fff1f3;border:1px solid #fecdd3;padding:3px 8px;border-radius:8px;font-weight:600;}}
  .src-tag{{font-size:11px;padding:3px 7px;border-radius:6px;}}
  .src-region{{background:#e0e7ff;color:#4338ca;}}
  .src-type{{background:#f0fdf4;color:#166534;}}
  .card-title{{font-size:17px;line-height:1.45;margin-bottom:8px;}}
  .card-title a{{color:var(--ink);text-decoration:none;}}
  .card-title a:hover{{color:var(--accent);}}
  .card-desc{{font-size:14px;color:var(--sub);}}
  .card-foot{{display:flex;justify-content:space-between;align-items:center;margin-top:13px;font-size:12.5px;flex-wrap:wrap;gap:6px;}}
  .source{{color:var(--sub);}}
  .link{{color:var(--accent);text-decoration:none;font-weight:600;white-space:nowrap;}}
  .link:hover{{text-decoration:underline;}}
  .gh-lang{{font-size:11px;background:#24292f;color:#e6edf3;padding:2px 8px;border-radius:6px;}}
  .gh-star{{font-size:11px;color:#d97706;font-weight:600;}}
  .vid-plat{{font-size:11px;background:#fee2e2;color:#b91c1c;padding:2px 8px;border-radius:6px;font-weight:600;}}
  .vid-views{{font-size:11px;color:var(--sub);}}
  .sources-panel{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:20px 0;font-size:12px;color:var(--sub);line-height:1.6;}}
  .sources-panel strong{{color:var(--ink);}}
  footer{{text-align:center;color:var(--sub);font-size:12px;margin-top:24px;padding:0 16px;}}
  footer a{{color:var(--accent);text-decoration:none;}}
  .empty{{text-align:center;color:var(--sub);padding:40px 0;display:none;}}
  @media(max-width:480px){{header h1{{font-size:22px;}}.card-title{{font-size:16px;}}.card-desc{{font-size:13.5px;}}header .meta{{gap:10px;}}header .meta b{{font-size:16px;}}}}
</style>
</head>
<body>
  <header>
    <div class="brand">AI · DAILY BRIEFING</div>
    <h1>{REPORT_TITLE}</h1>
    <div class="date">{REPORT_DATE}　{wd}</div>
    <div class="meta">
      <div><b>{TOTAL}</b>今日速览</div>
      <div><b>{HOT_COUNT}</b>头条精选</div>
      <div><b>{len([k for k in STATS if STATS[k]])}</b>大领域</div>
    </div>
    <div class="balance">
      <span>🇨🇳 国内 {DOMESTIC} 条</span>
      <div class="bar-wrap"><div class="bar-dom"></div><div class="bar-intl"></div></div>
      <span>🌍 国际 {INTERNATIONAL} 条</span>
    </div>
  </header>

  <div class="wrap">
    <div class="tabs" id="tabs">
      <button class="tab active" data-cat="all" onclick="filterCat('all')">全部<span class="tab-cnt">{{TOTAL}}</span></button>
      {tabs_html}
    </div>

    {cards_html}

    <div class="empty" id="empty">该分类下暂无内容</div>

    <div class="sources-panel">
      <strong>📡 今日信源覆盖</strong><br>{SOURCE_NOTE}
    </div>

    <footer>
      {REPORT_TITLE} · 自动化任务每日生成<br>
      国内外信源精选 · 权威媒体 + 视频平台 + GitHub 开源社区<br>
      <a href="../archive/index.html">📚 历史日报归档查询</a>
    </footer>
  </div>

<script>
  function filterCat(cat){{
    document.querySelectorAll('.tab').forEach(t=>t.classList.toggle('active',t.dataset.cat===cat));
    let n=0;
    document.querySelectorAll('.card').forEach(c=>{{
      const ok=(cat==='all'||c.dataset.cat===cat);
      c.style.display=ok?'':'none';if(ok)n++;
    }});
    document.getElementById('empty').style.display=n?'none':'block';
  }}
</script>
</body>
</html>'''


# =========================== 索引 & 归档（同 v1） ===========================
def update_index():
    index = {"reports": []}
    if os.path.exists(INDEX_JSON):
        try:
            with open(INDEX_JSON, "r", encoding="utf-8") as f:
                index = json.load(f)
        except Exception: pass
    reports = index.get("reports", [])
    reports = [r for r in reports if r.get("date") != REPORT_DATE]
    reports.append({
        "date": REPORT_DATE, "title": REPORT_TITLE, "total": TOTAL,
        "hot": HOT_COUNT, "domestic": DOMESTIC, "international": INTERNATIONAL,
        "categories": STATS, "file": f"../reports/{REPORT_DATE}.html",
        "headlines": [i["title"] for i in NEWS_DATA if i.get("hot")][:4],
    })
    reports.sort(key=lambda r: r["date"], reverse=True)
    index["reports"] = reports
    index["updated"] = datetime.datetime.now().isoformat(timespec="seconds")
    with open(INDEX_JSON, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
    return reports


def render_archive_html(reports):
    cards = []
    for r in reports:
        cats = r.get("categories", {})
        chips = "".join(
            f'<span class="chip" style="background:{CATEGORIES.get(k,{}).get("color","#888")}">'
            f'{CATEGORIES.get(k,{}).get("icon","")} {CATEGORIES.get(k,{}).get("label",k)} {v}</span>'
            for k, v in cats.items())
        heads = "".join(f'<li>🔥 {h}</li>' for h in r.get("headlines", []))
        d = datetime.date.fromisoformat(r["date"])
        wd = ["星期一","星期二","星期三","星期四","星期五","星期六","星期日"][d.weekday()]
        dom = r.get("domestic", 0); itl = r.get("international", 0)
        bal = f"🇨🇳{dom}/🌍{itl}" if dom or itl else ""
        cards.append(f'''
    <div class="item">
      <div class="item-top">
        <a class="item-date" href="{r['file']}">{r['date']}</a>
        <span class="item-wd">{wd}</span>
        <span class="item-bal">{bal}</span>
        <span class="item-num">{r['total']} 条 · {r['hot']} 头条</span>
      </div>
      <div class="chips">{chips}</div>
      {('<ul class="heads">'+heads+'</ul>') if heads else ''}
    </div>''')
    cards_html = "\n".join(cards)
    cats_opts = "".join(f'<option value="{k}">{m["icon"]} {m["label"]}</option>' for k, m in CATEGORIES.items())
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>AI 行业日报 · 历史归档</title>
<style>
  :root{{--bg:#f4f6fb;--card:#fff;--ink:#1a2233;--sub:#64748b;--line:#e8ecf3;--accent:#6366f1;}}
  *{{box-sizing:border-box;margin:0;padding:0;}}
  body{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;background:var(--bg);color:var(--ink);line-height:1.6;padding-bottom:40px;}}
  .wrap{{max-width:780px;margin:0 auto;padding:0 16px;}}
  header{{background:linear-gradient(135deg,#4f46e5,#0ea5e9);color:#fff;padding:26px 16px;text-align:center;border-radius:0 0 24px 24px;}}
  header h1{{font-size:22px;}}header p{{font-size:13px;opacity:.9;margin-top:4px;}}
  .tools{{display:flex;gap:8px;padding:16px 0 10px;flex-wrap:wrap;position:sticky;top:0;background:var(--bg);z-index:5;}}
  .tools input,.tools select{{flex:1;min-width:120px;padding:9px 12px;border:1px solid var(--line);border-radius:10px;font-size:14px;background:var(--card);color:var(--ink);}}
  .item{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:15px;margin-bottom:12px;box-shadow:0 2px 10px rgba(20,30,60,.04);}}
  .item-top{{display:flex;align-items:center;gap:10px;flex-wrap:wrap;}}
  .item-date{{font-size:17px;font-weight:800;color:var(--accent);text-decoration:none;}}
  .item-wd{{font-size:12px;color:var(--sub);background:#eef1f8;padding:2px 8px;border-radius:6px;}}
  .item-bal{{font-size:11px;color:#64748b;}}
  .item-num{{font-size:12px;color:var(--sub);margin-left:auto;}}
  .chips{{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0 0;}}
  .chip{{color:#fff;font-size:11.5px;padding:3px 9px;border-radius:7px;}}
  .heads{{margin:10px 0 0;padding-left:18px;font-size:13px;color:var(--sub);}} .heads li{{margin:2px 0;}}
  .empty{{text-align:center;color:var(--sub);padding:40px 0;}}
  footer{{text-align:center;color:var(--sub);font-size:12px;margin-top:20px;}} footer a{{color:var(--accent);text-decoration:none;}}
</style>
</head>
<body>
  <header><h1>📚 AI 行业日报 · 历史归档</h1><p>共 {len(reports)} 期 · 支持按日期、分类与关键词筛选</p></header>
  <div class="wrap">
    <div class="tools">
      <input id="q" type="text" placeholder="🔍 搜索日期 / 关键词…" oninput="apply()">
      <select id="cat" onchange="apply()"><option value="all">全部分类</option>{cats_opts}</select>
    </div>
    <div id="list">{cards_html}</div>
    <div class="empty" id="empty" style="display:none">未找到匹配的日报</div>
    <footer><a href="../reports/{REPORT_DATE}.html">← 返回最新日报</a></footer>
  </div>
<script>
  const ITEMS=Array.from(document.querySelectorAll('.item'));
  const CAT_MAP={{{", ".join(f'"{k}":"{m["label"]}"' for k,m in CATEGORIES.items())}}};
  function apply(){{const q=document.getElementById('q').value.trim().toLowerCase(),cat=document.getElementById('cat').value;let n=0;ITEMS.forEach(it=>{{const t=it.textContent.toLowerCase(),mq=!q||t.includes(q),mc=cat==='all'||t.includes(CAT_MAP[cat]||cat);const ok=mq&&mc;it.style.display=ok?'':'none';if(ok)n++;}});document.getElementById('empty').style.display=n?'none':'block';}}
</script>
</body>
</html>'''


def main():
    report_path = os.path.join(REPORTS_DIR, f"{REPORT_DATE}.html")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(render_report_html())
    print(f"[OK] 日报: {report_path}")

    reports = update_index()
    print(f"[OK] 索引: 共 {len(reports)} 期")

    archive_path = os.path.join(ARCHIVE_DIR, "index.html")
    with open(archive_path, "w", encoding="utf-8") as f:
        f.write(render_archive_html(reports))
    print(f"[OK] 归档: {archive_path}")

    print(f"\n=== {REPORT_DATE} 日报摘要 ===")
    print(f"总数: {TOTAL}  头条: {HOT_COUNT}  🇨🇳国内 {DOMESTIC}({DOM_PCT}%) / 🌍国际 {INTERNATIONAL}({INTL_PCT}%)")
    for k in ["tech","product","industry","academic","capital","github","video"]:
        if STATS.get(k):
            m = CATEGORIES[k]
            print(f"  {m['icon']} {m['label']}: {STATS[k]} 条")


if __name__ == "__main__":
    main()
