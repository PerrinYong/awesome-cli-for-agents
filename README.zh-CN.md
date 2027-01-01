# Awesome CLI for Agents

[![Awesome](https://awesome.re/badge-flat2.svg)](https://awesome.re) [![Validate Catalog](https://github.com/PerrinYong/awesome-cli-for-agents/actions/workflows/validate.yml/badge.svg)](https://github.com/PerrinYong/awesome-cli-for-agents/actions/workflows/validate.yml) · [English](README.md) · **简体中文**

**108 个工具、4 份规范与指南、93 条命令示例。** 为编程助手选一个合适的命令行工具，检索代码、排查构建故障或处理数据。

**[在线筛选](https://perrinyong.github.io/awesome-cli-for-agents/)** · [接入编程助手](#接入编程助手) · [压缩实测](benchmarks/RESULTS.md) · [评分报告](EVALUATIONS.md) · [提交工具](https://github.com/PerrinYong/awesome-cli-for-agents/issues/new?template=submit-cli.yml) · [llms.txt](llms.txt)

## 按任务选工具

按特性筛选  [结构化输出](https://perrinyong.github.io/awesome-cli-for-agents/?trait=json) · [非交互](https://perrinyong.github.io/awesome-cli-for-agents/?trait=non-interactive) · [精简输出](https://perrinyong.github.io/awesome-cli-for-agents/?trait=token-lean) · [试运行或预览](https://perrinyong.github.io/awesome-cli-for-agents/?trait=dry-run) · [无头运行](https://perrinyong.github.io/awesome-cli-for-agents/?trait=headless)

| 任务 | 代表工具或规范 | 条目 |
| :--- | :--- | ---: |
| [精简日志与管理技能](#输出压缩mcp-桥接与-skill-工具链) | `jc` · `rtk` · `npx skills` | 12 |
| [检索代码与梳理依赖](#代码库打包知识图谱与结构化检索) | `ast-grep` · `repomix` · `rg` | 16 |
| [提取网页与自动化浏览器](#无头浏览器网页提取与桌面控制) | `agent-browser` · `bsk` · `xh` | 15 |
| [评审 PR 与管理工作树](#git并行-worktree-与代码托管流) | `gh` · `glab` · `wt` | 6 |
| [排查 CI 与部署故障](#cicd云平台与-devops-运维) | `act` · `fly` · `stern` | 18 |
| [查询数据与编辑文档](#数据库office-文档工作区与结构化数据) | `duckdb` · `jq` · `officecli` | 14 |
| [渲染图表、视频与三维模型](#无头-3d排版架构图与视觉审计引擎) | `d2` · `ovs` · `typst` | 9 |
| [静态检查、测试与性能对比](#静态验证基准测试安全与审计) | `hyperfine` · `ruff` · `shellcheck` | 18 |
| [设计 CLI 与编写 Agent 指令](#规范与-agent-first-cli-设计指南) | `Agent Skills` · `AGENTS.md` | 4 |

**核验范围** · **链接** 表示核对过项目入口。**上游** 表示对照文档、源码或帮助信息核对过用法。**实测** 表示有特定任务的可复现样本。

在工具分类下展开命令示例。运行前请确认依赖和登录状态，替换示例路径，并检查是否会写文件或调用远端服务。

## 输出压缩、MCP 桥接与 Skill 工具链

| 项目 | 适用场景 | 核验 |
| :--- | :--- | :--- |
| [agnix](https://github.com/agent-sh/agnix) | 提交前检查 AGENTS.md、钩子与 SKILL.md 配置错误，确保 Agent 技能按预期加载。 | 上游 |
| [CLI Printing Press](https://github.com/mvanhorn/cli-printing-press) | 为 Web API 生成支持 JSON 输出、字段筛选和试运行的命令行客户端。 | 链接 |
| [Context Mode](https://github.com/mksglu/context-mode) | 在沙箱中运行命令，按需检索日志，避免把全文送入上下文。 | 链接 |
| [jc (JSON Convert)](https://github.com/kellyjonbrazil/jc) | 将 dig、df、ps 等传统命令输出转为带类型 JSON，让 Agent 直接取值而少写脆弱正则。 | 上游 |
| [KITE](https://github.com/memoket/memoket-kite) | 在本地保存项目决策，用 JSON 记录核对 Agent 检索过哪些记忆。 | 上游 |
| [llm](https://github.com/simonw/llm) | 通过管道调用本地或远程模型，将提示词与回答记录到 SQLite。 | 上游 |
| [MCPorter](https://github.com/openclaw/mcporter) | 从终端调用 MCP 工具，或为指定服务器生成独立 CLI。 | 上游 |
| [Ratchet](https://github.com/itsthecsguy/ratchet) | 静态检查 CLAUDE.md、AGENTS.md 与 SKILL.md 中的规则，用退出码报告违规项。 | 上游 |
| [rtk (Rust Token Killer)](https://github.com/rtk-ai/rtk) | 包装冗长的 Git、构建与测试命令，先剔除重复样板输出再送入 Agent 上下文。 | 上游 |
| [skills (Vercel Labs)](https://github.com/vercel-labs/skills) | 跨编程助手查看、安装和更新 SKILL.md 技能包。 | 上游 |
| [TokenJuice](https://github.com/vincentkoc/tokenjuice) | 包装已有命令，合并重复日志行并精简堆栈信息。 | 上游 |
| [x-cmd](https://github.com/x-cmd/x-cmd) | 通过 Shell 模块运行开发工具，在管道里筛选 JSON 或 YAML 数据。 | 链接 |

<details>
<summary>查看 9 条命令示例</summary>

| 工具 | 示例命令 |
| :--- | :--- |
| agnix | `agnix .` |
| jc (JSON Convert) | `jc dig example.com \| jq -r '.[].answer[].data'` |
| KITE | `kite receipts --json` |
| llm | `llm "extract text" -a scanned-document.jpg` |
| MCPorter | `npx mcporter list https://mcp.context7.com/mcp --brief` |
| Ratchet | `ratchet lint` |
| rtk (Rust Token Killer) | `rtk git status` |
| skills (Vercel Labs) | `npx skills list` |
| TokenJuice | `tokenjuice wrap -- git status` |

</details>

[↑ 按任务选工具](#按任务选工具)

## 代码库打包、知识图谱与结构化检索

| 项目 | 适用场景 | 核验 |
| :--- | :--- | :--- |
| [AOCI Code](https://github.com/aoci-spec/aoci-code) | 用 Git 管理模块和数据库结构图，检查它与代码是否一致。 | 上游 |
| [ast-grep](https://github.com/ast-grep/ast-grep) | 按语法树精准搜索并批量改写代码模式，替代脆弱正则，支持修改前预览匹配结果。 | 上游 |
| [CocoIndex Code](https://github.com/cocoindex-io/cocoindex-code) | 为本地仓库建立语义索引，按路径或语言缩小搜索范围。 | 上游 |
| [code-review-graph](https://github.com/tirth8205/code-review-graph) | 从变更文件追踪依赖，定位评审时需要关注的代码和测试。 | 上游 |
| [code2prompt](https://github.com/mufeedvh/code2prompt) | 将选定文件和 Git 差异整理为 Markdown 提示词，估算 Token 用量。 | 上游 |
| [fd](https://github.com/sharkdp/fd) | 按文件名、扩展名或类型快速定位文件，自动跳过构建产物与忽略目录。 | 上游 |
| [GitIngest](https://github.com/coderamp-labs/gitingest) | 把本地目录或 GitHub 仓库一键整理为目录树与纯文本摘要，并给出 Token 估算。 | 上游 |
| [Graphify](https://github.com/Graphify-Labs/graphify) | 把源码、SQL 结构、配置和文档关联为可查询的知识图谱。 | 链接 |
| [OpenWiki](https://github.com/langchain-ai/openwiki) | 从仓库生成架构文档，随代码变化增量更新。 | 链接 |
| [ProjectAtlas](https://github.com/styler-ai/ProjectAtlas) | 用 atlas 查询本地代码的入口、符号关系和文件摘要。与数据库工具 Atlas 同名。 | 上游 |
| [Repomix](https://github.com/yamadashy/repomix) | 将选定源码打包为 XML 或 Markdown，附带逐文件 Token 统计与敏感信息检查。 | 上游 |
| [ripgrep](https://github.com/BurntSushi/ripgrep) | 在大型仓库中高速定位匹配行，默认遵循 .gitignore 并限制命中数量，避免盲目读全文。 | 上游 |
| [ripwire](https://github.com/redhat-et/ripwire) | 提取符号定义和调用位置，聚焦需要评审的代码路径。 | 上游 |
| [roam-code](https://github.com/Cranot/roam-code) | 重构时追踪调用方、比较实现并检查架构边界。 | 上游 |
| [sd](https://github.com/chmln/sd) | 用标准正则替代易错的 sed 转义做跨文件替换，并先用 --preview 安全预览改动。 | 上游 |
| [Tokei](https://github.com/XAMPPRocky/tokei) | 动手修改陌生仓库前，按语言统计代码、注释和空行并导出 JSON，快速判断项目体量。 | 上游 |

<details>
<summary>查看 14 条命令示例</summary>

| 工具 | 示例命令 |
| :--- | :--- |
| AOCI Code | `aoci --repo . verify --json` |
| ast-grep | `ast-grep --pattern 'var code = $PATTERN' --lang ts` |
| CocoIndex Code | `ccc search "authentication logic"` |
| code-review-graph | `code-review-graph build` |
| code2prompt | `code2prompt path/to/project --output-file prompt.txt` |
| fd | `fd -e md` |
| GitIngest | `gitingest /path/to/directory` |
| ProjectAtlas | `atlas next "where is watch refresh implemented?"` |
| Repomix | `repomix --include "src/**/*.ts,**/*.md"` |
| ripgrep | `rg --json pattern .` |
| ripwire | `ripwire . --test-gate` |
| roam-code | `roam --json impact calculate_total` |
| sd | `sd --preview 'old_name' 'new_name' file.txt` |
| Tokei | `tokei ./foo --output json` |

</details>

[↑ 按任务选工具](#按任务选工具)

## 无头浏览器、网页提取与桌面控制

| 项目 | 适用场景 | 核验 |
| :--- | :--- | :--- |
| [agent-browser](https://github.com/vercel-labs/agent-browser) | 获取浏览器无障碍树快照，通过元素引用执行操作。 | 上游 |
| [agent-desktop](https://github.com/vercel-labs/agent-desktop) | 检查原生应用窗口、抓取屏幕并模拟输入。 | 上游 |
| [Agent-Reach](https://github.com/Panniantong/Agent-Reach) | 通过统一命令检索多个平台，按链接选择对应的内容读取器。 | 上游 |
| [browser-control](https://github.com/keon/browser-control) | 通过 DevTools 协议检查 Chromium 页面结构并收集控制台消息。 | 上游 |
| [BrowserSkill](https://github.com/Tencent/BrowserSkill) | 借助扩展检查现有浏览器会话，关联页面操作与网络请求。 | 上游 |
| [Firecrawl CLI](https://github.com/firecrawl/cli) | 把网页提取成 Markdown，或选择搜索结果字段后按 JSON Lines 输出。 | 上游 |
| [Keenable CLI](https://github.com/keenableai/keenable-cli) | 在无需先配 API Key 的场景下搜索网页并抓取干净 Markdown，支持 --json、--fields 与 --jq 输出。 | 上游 |
| [Lightpanda](https://github.com/lightpanda-io/browser) | 用支持 Chrome DevTools 协议的无头浏览器运行脚本。 | 上游 |
| [Moli](https://github.com/lexmount/moli) | 无界面加载网页，将渲染后的内容导出为 HTML 或 Markdown。 | 链接 |
| [Obscura](https://github.com/h4ckf0r0day/obscura) | 在无头浏览器中执行 JavaScript，提取页面中的结构化内容。 | 链接 |
| [OpenCLI](https://github.com/jackwener/OpenCLI) | 通过站点专用子命令查询 Web 应用并返回结构化结果。 | 上游 |
| [OpenSERP](https://github.com/karust/openserp) | 通过终端或自托管 API 查询多个搜索引擎，统一结果格式。 | 上游 |
| [shot-scraper](https://github.com/simonw/shot-scraper) | 用 Playwright 截取网页或执行 JavaScript 读取页面数据。 | 链接 |
| [Trafilatura](https://github.com/adbar/trafilatura) | 剥离网页导航栏、广告和模板噪声，提取干净的正文与元数据并导出 JSON 或 Markdown。 | 上游 |
| [xh](https://github.com/ducaale/xh) | 发送带 JSON 请求体的 HTTP 请求，用 --check-status 将 HTTP 错误传给脚本。 | 上游 |

<details>
<summary>查看 12 条命令示例</summary>

| 工具 | 示例命令 |
| :--- | :--- |
| agent-browser | `npx agent-browser open example.com` |
| agent-desktop | `agent-desktop snapshot --app Finder -i` |
| Agent-Reach | `agent-reach channels` |
| browser-control | `browser-control snapshot` |
| BrowserSkill | `bsk doctor` |
| Firecrawl CLI | `firecrawl search "..." --jsonl --select title,url` |
| Keenable CLI | `keenable search "AI news" --json` |
| Lightpanda | `./lightpanda run session.js` |
| OpenCLI | `opencli list --site github` |
| OpenSERP | `openserp serve` |
| Trafilatura | `trafilatura --output-format json -i page.html` |
| xh | `xh --check-status https://example.com` |

</details>

[↑ 按任务选工具](#按任务选工具)

## Git、并行 Worktree 与代码托管流

| 项目 | 适用场景 | 核验 |
| :--- | :--- | :--- |
| [Difftastic](https://github.com/Wilfred/difftastic) | 按语法树对比代码变更，区分真实逻辑改动与纯排版换行，减少评审噪声。 | 上游 |
| [GitHub CLI](https://github.com/cli/cli) | 用 --json 与内置 --jq 精准拉取 PR、Issue 和失败工作流记录，免去解析对齐文本表。 | 上游 |
| [GitLab CLI](https://gitlab.com/gitlab-org/cli) | 以 JSON 查看合并请求，从终端读取 GitLab CI 日志。 | 上游 |
| [Jujutsu (jj)](https://github.com/jj-vcs/jj) | 管理兼容 Git 的变更，查看操作日志并撤销本地操作。 | 链接 |
| [Worktrunk](https://github.com/max-sixty/worktrunk) | 为并行任务创建、切换和列出相互独立的 Git 工作树。 | 上游 |
| [wtp (Worktree Plus)](https://github.com/satococoa/wtp) | 创建 Git 工作树，设置分支跟踪并复制指定环境文件。 | 上游 |

<details>
<summary>查看 5 条命令示例</summary>

| 工具 | 示例命令 |
| :--- | :--- |
| Difftastic | `difft --check-only --exit-code before.js after.js` |
| GitHub CLI | `gh pr list --limit 20 --json number,title,state --jq '.[]'` |
| GitLab CLI | `glab mr list --assignee=@me` |
| Worktrunk | `wt list` |
| wtp (Worktree Plus) | `wtp list` |

</details>

[↑ 按任务选工具](#按任务选工具)

## CI/CD、云平台与 DevOps 运维

| 项目 | 适用场景 | 核验 |
| :--- | :--- | :--- |
| [act](https://github.com/nektos/act) | 在本地 Docker 中运行 GitHub Actions 工作流，复现 CI 故障。 | 链接 |
| [Cloudflare Wrangler](https://github.com/cloudflare/workers-sdk) | 试运行 Cloudflare Workers 部署，查看在线 Worker 的实时日志。 | 链接 |
| [Dagger](https://github.com/dagger/dagger) | 定义容器化构建和测试流程，在本地与 CI 中复用。 | 链接 |
| [flyctl](https://github.com/superfly/flyctl) | 查询 Fly.io 应用状态，管理机器和部署。 | 上游 |
| [Helm](https://github.com/helm/helm) | 无交互管理 Kubernetes Release，用 --output json 查看状态并用 --dry-run 预演升级改动。 | 上游 |
| [JOps for Jenkins](https://github.com/PerrinYong/jops-for-jenkins)（维护者项目） | 无需反复点击网页，直接将 Jenkins 队列项关联到构建、切片失败阶段日志并对比任务 XML。 | 上游 |
| [just](https://github.com/casey/just) | 把项目常用构建、检查和测试命令固化在 justfile 中，让 Agent 先发现再调用，避免乱猜参数。 | 上游 |
| [kubeconform](https://github.com/yannh/kubeconform) | 在动用集群前离线校验 Kubernetes YAML 清单，以 JSON 诊断提前发现 Schema 和 CRD 错误。 | 上游 |
| [LogCLI (Loki)](https://github.com/grafana/loki) | 排查 Grafana Loki 后端故障时输出精简 JSONL 日志，用 --quiet 抑制无关元数据干扰。 | 上游 |
| [OpenTofu](https://github.com/opentofu/opentofu) | 应用基础设施变更前，用 tofu show -json 导出变更计划，让 Agent 先审查影响范围。 | 上游 |
| [otel-cli](https://github.com/equinix-labs/otel-cli) | 从 CI 任务或 Shell 脚本直接发送 OpenTelemetry Span 与事件，无需改业务代码即可验证链路追踪。 | 上游 |
| [Railway CLI](https://github.com/railwayapp/cli) | 以 JSON 查看关联的 Railway 环境，读取构建或运行日志。 | 上游 |
| [Revyl CLI](https://github.com/RevylAI/revyl-cli) | 从终端启动云端 iOS 模拟器或 Android 仿真器并测试应用。 | 上游 |
| [Stern](https://github.com/stern/stern) | 按标签、正则或时间窗口聚合多个 Kubernetes Pod 和容器的日志。 | 链接 |
| [uv](https://github.com/astral-sh/uv) | 用 uv run 和 uvx 在隔离环境中快速运行 Python 脚本与临时 CLI 工具，避免污染全局环境。 | 上游 |
| [Vercel CLI](https://github.com/vercel/vercel) | 构建并部署预览环境，获取地址供端到端测试使用。 | 上游 |
| [XcodeGen](https://github.com/yonaskolb/XcodeGen) | 从可读的 YAML 规范重新生成 .xcodeproj，避免 Agent 手改 XML 工程文件导致损坏或冲突。 | 上游 |
| [Zipline CLI](https://zipline.fast/docs/for-agents) | 在 Zipline 上查找失败的 GitHub Actions 任务、筛选日志并等待重跑结果。 | 上游 |

<details>
<summary>查看 14 条命令示例</summary>

| 工具 | 示例命令 |
| :--- | :--- |
| flyctl | `fly status` |
| Helm | `helm list --output json` |
| JOps for Jenkins | `jops run find --param BRANCH=main --param VERSION=1.2.0 team/app` |
| just | `just --dump --dump-format json` |
| kubeconform | `kubeconform -output json -summary deploy.yaml` |
| LogCLI (Loki) | `logcli query --output=jsonl --quiet '{service_name="website"}'` |
| OpenTofu | `tofu show -json plan.out` |
| otel-cli | `otel-cli span --service ci --name build --start 1 --end 2` |
| Railway CLI | `railway status --json` |
| Revyl CLI | `revyl auth status --json` |
| uv | `uv run --no-project python -c "print('ok')"` |
| Vercel CLI | `vercel upgrade --dry-run --json` |
| XcodeGen | `xcodegen generate --spec project.yml` |
| Zipline CLI | `zipline runs --failed` |

</details>

[↑ 按任务选工具](#按任务选工具)

## 数据库、Office 文档、工作区与结构化数据

| 项目 | 适用场景 | 核验 |
| :--- | :--- | :--- |
| [Atlas](https://github.com/ariga/atlas) | 检查数据库结构与迁移脚本，预览将要执行的变更。 | 上游 |
| [DuckDB CLI](https://github.com/duckdb/duckdb) | 在本地用 SQL 聚合筛选大体积 CSV、JSON 或 Parquet 文件，避免整张原始表进入上下文。 | 上游 |
| [Google Workspace CLI](https://github.com/googleworkspace/cli) | 用社区维护的 gws 查询云端硬盘、Gmail 和表格，并预览支持试运行的操作。 | 上游 |
| [gron](https://github.com/tomnomnom/gron) | 在 jq 表达式过于复杂时把深层嵌套 JSON 拍平为可 grep 的赋值行，筛选后再用 --ungron 还原。 | 上游 |
| [jq](https://github.com/jqlang/jq) | 把冗长的 JSON 响应裁剪到真正需要的几个字段，避免原始 API 返回值挤爆上下文。 | 上游 |
| [Leviathan](https://github.com/elstongun/leviathan) | 索引 JSONL、CSV 或 SQLite 导出数据，按相关度返回带来源的匹配项。 | 上游 |
| [Miller (mlr)](https://github.com/johnkerl/miller) | 流式过滤、关联、重塑并互转 CSV、TSV、JSON 和 JSONL 记录，免去把整张表塞进上下文。 | 上游 |
| [Neon CLI](https://github.com/neondatabase/neonctl) | 管理隔离的 Postgres 分支，以 JSON 查看项目元数据。 | 上游 |
| [OfficeCLI](https://github.com/iOfficeAI/OfficeCLI) | 无需启动 Office 桌面应用即可检查和编辑 Word、Excel 和 PowerPoint 文件。 | 上游 |
| [Pandoc](https://github.com/jgm/pandoc) | 把 DOCX、HTML、LaTeX 与 EPUB 转成干净的 Markdown 或 JSON AST，方便 Agent 直接阅读文档。 | 上游 |
| [qsv](https://github.com/dathere/qsv) | 在读入行数据前先探查混乱 CSV/TSV 的空值、类型分布与异常值，并按需做 SQL 切片。 | 上游 |
| [sqlite-utils](https://github.com/simonw/sqlite-utils) | 一条命令完成本地 SQLite 表结构查看、CSV/JSON 导入及精简 JSON 查询导出。 | 上游 |
| [Supabase CLI](https://github.com/supabase/cli) | 在本地运行 Postgres，比较数据库结构并生成 TypeScript 类型。 | 上游 |
| [yq](https://github.com/mikefarah/yq) | 用类似 jq 的表达式精准读写 YAML、TOML、XML 和 JSON 配置，减少整文件手改出错。 | 上游 |

<details>
<summary>查看 14 条命令示例</summary>

| 工具 | 示例命令 |
| :--- | :--- |
| Atlas | `atlas schema inspect -u "postgres://localhost:5432/mydb"` |
| DuckDB CLI | `duckdb -json -c "SELECT * FROM 'data.parquet' LIMIT 10"` |
| Google Workspace CLI | `gws drive files list --params '{"pageSize": 5}'` |
| gron | `gron data.json \| grep tested` |
| jq | `jq -c '[.categories[].items[] \| {name,language}] \| .[:5]' data/catalog.json` |
| Leviathan | `leviathan search -g acme "sso login loop after password reset"` |
| Miller (mlr) | `mlr --icsv --ojson filter '$stars > 40000' tools.csv` |
| Neon CLI | `neonctl projects list --api-key <neon_api_key>` |
| OfficeCLI | `officecli get deck.pptx '/slide[1]/shape[1]' --json` |
| Pandoc | `pandoc report.docx -t gfm` |
| qsv | `qsv stats --help --format json` |
| sqlite-utils | `sqlite-utils tables dogs.db --counts` |
| Supabase CLI | `supabase db diff` |
| yq | `yq '.a.b[0].c' file.yaml` |

</details>

[↑ 按任务选工具](#按任务选工具)

## 无头 3D、排版、架构图与视觉审计引擎

| 项目 | 适用场景 | 核验 |
| :--- | :--- | :--- |
| [Baku](https://github.com/anomalyco/baku) | 在常驻的无头 Blender 进程中执行场景脚本，通过快照恢复编辑前的状态。 | 链接 |
| [Bonedry](https://github.com/wrong-nebula/bonedry) | 在无界面环境中处理骨骼绑定、逆向运动学和程序化动画。 | 上游 |
| [D2](https://github.com/d2lang/d2) | 校验文本图表定义，渲染为 SVG、PNG 或 PDF。 | 上游 |
| [mermaid-cli](https://github.com/mermaid-js/mermaid-cli) | 将 Mermaid 定义或 Markdown 中的图表渲染为 SVG、PNG 或 PDF。 | 上游 |
| [Multiplane](https://github.com/LBEILC/Multiplane) | 在本地把 HTML 场景渲染成视频，逐条输出 JSON 进度事件。 | 上游 |
| [OrkasVideoStudio](https://github.com/Orkas-AI/Orkas-VideoStudio) | 裁剪和拼接素材、添加字幕、渲染 MP4，通过标准输出返回 JSON 结果。 | 上游 |
| [Sculta](https://github.com/wrong-nebula/sculta) | 用脚本构造三维几何体，检查网格并导出 GLB 或 STEP 模型。 | 上游 |
| [TabRetake](https://github.com/gnawbit/tabretake) | 以 JSON 输出演示脚本的校验结果，在无头浏览器中回放操作，确认流程后再渲染 GIF 或 MP4。 | 上游 |
| [Typst](https://github.com/typst/typst) | 将简洁标记文本快速编译为 PDF，出错时返回精确源码行号，便于 Agent 闭环修正。 | 上游 |

<details>
<summary>查看 8 条命令示例</summary>

| 工具 | 示例命令 |
| :--- | :--- |
| Bonedry | `./target/release/bonedry eval --out examples/forma_planner/arm.puffer.py examples/forma_planner/arm_rl.bd` |
| D2 | `d2 validate hello.d2 --json` |
| mermaid-cli | `mmdc -i input.mmd -o output.svg` |
| Multiplane | `npx multiplane render examples/alpha.html --format webm --alpha` |
| OrkasVideoStudio | `ovs doctor` |
| Sculta | `sculta eval --out part.glb part.sculta` |
| TabRetake | `tabretake validate --config demo.json --json` |
| Typst | `typst compile path/to/source.typ path/to/output.pdf` |

</details>

[↑ 按任务选工具](#按任务选工具)

## 静态验证、基准测试、安全与审计

| 项目 | 适用场景 | 核验 |
| :--- | :--- | :--- |
| [actionlint](https://github.com/rhysd/actionlint) | 推送前本地拦截错误的 GitHub Actions 表达式、运行器标签和非法参数，省去反复等待 CI。 | 上游 |
| [Biome](https://github.com/biomejs/biome) | 用单一高速命令统一 JS/TS/CSS 格式化与静态检查，并输出结构化 JSON 诊断。 | 上游 |
| [Fallow](https://github.com/fallow-rs/fallow) | 在重构或瘦身前快速定位 JS/TS 仓库中的未用导出、孤立文件和死代码。 | 上游 |
| [fast-anything](https://github.com/EL4CTEO/fast-anything) | 测量工作负载，在独立副本中比较候选改动前后的耗时。 | 上游 |
| [Gitleaks](https://github.com/gitleaks/gitleaks) | 在工作区或 Git 历史中提前拦截泄露的密钥和令牌，生成 JSON 或 SARIF 报告。 | 上游 |
| [hadolint](https://github.com/hadolint/hadolint) | 在耗时构建镜像前检查 Dockerfile 的未固定标签、不安全指令和内联 Shell 问题，支持 JSON 输出。 | 上游 |
| [Hurl](https://github.com/Orange-OpenSource/hurl) | 把接口冒烟测试写成纯文本请求与断言文件，让 Agent 直接运行、阅读、修改并凭退出码判断。 | 上游 |
| [hyperfine](https://github.com/sharkdp/hyperfine) | 通过预热后的多次采样验证重构是否真的更快，并导出结构化耗时统计 JSON。 | 上游 |
| [jscpd](https://github.com/kucherenko/jscpd) | 定位跨文件重复代码块，将结果导出为 JSON 或 SARIF。 | 上游 |
| [Maestro](https://github.com/mobile-dev-inc/Maestro) | 用可读的 YAML 描述端到端操作流，自动化验证 iOS、Android 和 Web 界面而减少易碎选择器。 | 链接 |
| [Promptfoo](https://github.com/promptfoo/promptfoo) | 在 CI 中运行提示词和 Agent 回归用例，对照预期结果检查输出。 | 上游 |
| [Ruff](https://github.com/astral-sh/ruff) | 毫秒级发现 Python 代码问题，支持 JSON 诊断与 --diff 预览修复，配合字段投影大幅省 Token。 | [实测](benchmarks/RESULTS.md) |
| [Semgrep](https://github.com/semgrep/semgrep) | 跨语言匹配代码模式，将静态分析结果导出为 JSON 或 SARIF。 | 上游 |
| [ShellCheck](https://github.com/koalaman/shellcheck) | 在 CI 运行前发现 Shell 脚本中的引号、通配和分词隐患，输出 JSON 或 gcc 诊断。 | 上游 |
| [SkillSpector](https://github.com/NVIDIA/SkillSpector) | 检查技能包中的提示注入和数据泄露风险，导出 SARIF 报告。 | 上游 |
| [SQLFluff](https://github.com/sqlfluff/sqlfluff) | 按 Postgres、BigQuery、Snowflake 等方言检查并自动格式化 SQL，以 JSON 报告违规项。 | 上游 |
| [tflint](https://github.com/terraform-linters/tflint) | 在执行计划前提前发现错误的 Terraform 资源类型、未用变量和废弃语法，输出结构化 JSON。 | 上游 |
| [Trivy](https://github.com/aquasecurity/trivy) | 检查容器、文件系统和基础设施配置中的漏洞与错误配置。 | 上游 |

<details>
<summary>查看 17 条命令示例</summary>

| 工具 | 示例命令 |
| :--- | :--- |
| actionlint | `actionlint -format '{{json .}}'` |
| Biome | `npx @biomejs/biome ci` |
| Fallow | `npx fallow fix --dry-run` |
| fast-anything | `fast-anything doctor` |
| Gitleaks | `gitleaks dir ~/leaky-repo/ --report-path report.json --report-format json` |
| hadolint | `hadolint -f json Dockerfile` |
| Hurl | `hurl --test integration/*.hurl` |
| hyperfine | `hyperfine --runs 5 'sleep 0.3'` |
| jscpd | `jscpd --reporters ai /path/to/source` |
| Promptfoo | `promptfoo eval` |
| Ruff | `ruff check --output-format json .` |
| Semgrep | `semgrep -e '$X == $X' --lang=py path/to/src` |
| ShellCheck | `shellcheck myscripts/*.sh` |
| SkillSpector | `skillspector scan /scan --no-llm` |
| SQLFluff | `sqlfluff lint --dialect postgres --format json query.sql` |
| tflint | `tflint --format json` |
| Trivy | `trivy fs --scanners vuln,secret,misconfig myproject/` |

</details>

[↑ 按任务选工具](#按任务选工具)

## 规范与 Agent-First CLI 设计指南

| 项目 | 适用场景 | 核验 |
| :--- | :--- | :--- |
| [Agent Skills Specification (SKILL.md)](https://agentskills.io/home) | 定义可移植的技能包，包含指令、元数据和可选辅助脚本。 | 链接 |
| [AGENTS.md Specification](https://github.com/agentsmd/agents.md) | 记录仓库特有的构建、测试与协作规则，供编程助手读取。 | 链接 |
| [Command Line Interface Guidelines (clig.dev)](https://github.com/cli-guidelines/cli-guidelines) | 设计可预测的命令输出、退出码和无终端环境下的行为。 | 链接 |
| [llms.txt Specification](https://github.com/AnswerDotAI/llms-txt) | 用 Markdown 提供一次请求即可获取的文档索引。 | 链接 |

[↑ 按任务选工具](#按任务选工具)

## 接入编程助手

安装[选型技能](SKILL.md)，让编程助手按任务选择工具并控制输出长度。

```bash
npx skills add PerrinYong/awesome-cli-for-agents
```

临时查询可直接读取 [llms.txt](https://raw.githubusercontent.com/PerrinYong/awesome-cli-for-agents/main/llms.txt)。脚本可按 `traits`、`language` 或 `evidence` 筛选 [catalog.json](data/catalog.json)。

**控制输出量。** [Ruff 样本](benchmarks/RESULTS.md)中，同样 16 条诊断，纯文本为 4,414 字节，原始 JSON 为 9,034 字节，只保留五个字段后为 1,521 字节。建议限制行数、选择必要字段，并检查退出码。

**延伸阅读：** [《MCP、Skill 与 CLI 的区别：从 Agent Harness 看工具架构与上下文开销》](https://perrinyong.com/notes/mcp-skill-cli-and-agent-harness-architecture/)拆解了 MCP 按需检索、Skill 渐进披露与 CLI 字段投影各自的适用边界。

## 参与维护

[提名工具](https://github.com/PerrinYong/awesome-cli-for-agents/issues/new?template=submit-cli.yml)或[认领征集任务](https://github.com/PerrinYong/awesome-cli-for-agents/issues?q=is%3Aopen+is%3Aissue+label%3A%22good+first+issue%22)。收录标准、[评分标准](RUBRIC.md)、实测评估与作者关系披露见[贡献指南](CONTRIBUTING.md)。

[订阅更新](https://perrinyong.github.io/awesome-cli-for-agents/feed.xml) · [CC0 1.0](LICENSE) · [Perrin Yong](https://perrinyong.com/) 与社区贡献者
