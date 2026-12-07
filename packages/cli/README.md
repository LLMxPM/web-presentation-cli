# Web Presentation CLI (`wp`)

面向 `web-presentation` AI 演示文稿创作平台的官方命令行与 Agent 工具包。

External API 路径、Scope、错误码、幂等和异步任务语义以主仓 [External Agent API v1 契约](https://github.com/LLMxPM/web-presentation/blob/dev/docs/developer/reference/external-agent-api.md) 为准；CLI 命令和参数以本仓 `wp --help` 与 CLI 实施文档为准。

## 安装与快速开始

```bash
# 从 PyPI 安装公开发行版
uv tool install web-presentation-cli
# 或使用 pipx
pipx install web-presentation-cli

# 验证安装
wp --version
wp --help
```

需要 Python 3.11+。如果使用 `uv` 安装后终端找不到 `wp`，运行 `uv tool update-shell` 并重新打开终端。

从源码开发时才需要以下命令，普通用户不需要克隆仓库：

```bash
# 在 CLI 仓库根目录安装 CLI
uv pip install -e ./packages/cli
```

登录 Web Presentation 后，进入“账户设置” → “访问令牌 (PAT)”创建令牌，并授权准备操作的工作空间和所需权限。令牌明文只展示一次，不要发送给智能体或写入项目文件。

```bash
# 本地环境；PAT 会在终端中隐藏输入
wp login

# 自建或远程环境；Backend 根地址不要包含 /api/v1
wp login --endpoint https://presentation.example.com

# 检查环境与连通性
wp doctor

# 查看授权的工作空间并切换当前工作空间
wp workspace list
wp workspace use <workspace_id>

# 查看并切换默认 Profile（Profile 保存 Backend 地址、PAT 和默认工作空间）
wp profile list
wp profile use production
```

配置保存在当前用户的 `~/.web-presentation/config.json`。除非用于已妥善保护的无人值守环境，否则不要使用 `--token` 把 PAT 直接放入命令，以免进入 Shell 历史。

## Agent Skill 管理

CLI 内置 `web-presentation` Skill，可离线安装到 `.agents/skills` 目录。交互式终端省略参数时会引导选择全局或项目范围；脚本、管道或 JSON 模式必须显式传入 `--scope`。

```bash
# 当前用户全局安装 (~/.agents/skills/web-presentation)
wp skill install --scope global

# 当前项目安装 (<project>/.agents/skills/web-presentation)；默认解析 Git 根目录，也可用 --project-dir 指定
wp skill install --scope project

# 状态与卸载
wp skill status --scope global
wp skill uninstall --scope global --yes

# 只预览目标，或导出根目录包含 SKILL.md 的通用 ZIP
wp skill install --scope project --dry-run
wp skill export web-presentation
```

获取短期预览地址：

```bash
wp preview get --project-id <project_id>
wp preview get --project-id <project_id> --route overview
MSYS_NO_PATHCONV=1 wp preview get --project-id <project_id> --route /overview
wp preview get --page-id <page_id>
```

项目和页面目标共用同一个预览命令与 API Client 方法；页面模块入口由 Backend 解析。Windows Git Bash 会在 Python 启动前把 `/overview` 改写为本地路径，因此默认示例不带前导斜杠；API JSON 中的 `/overview` 仍然合法。单纯加引号不能关闭该转换。

下载已知构建任务产物或历史截图内容：

```bash
wp project build artifact <project_id> <build_job_id> --output .tmp/web-presentation/build.zip
wp page screenshot <page_id> --screenshot-id <content_hash> --output .tmp/web-presentation/history.png
```

构建产物命令只下载、不发起或查询构建任务；`local_sha256` 是本地落盘校验值。截图内容下载不刷新最新截图，内容不存在时返回 404，不回退最新图。

JSON 输出模式：

```bash
wp --json project list
wp --raw project list
```

`--json` 输出面向 Agent 的稳定字段；`--raw` 输出 Backend 原始 JSON，二者不能同时使用。预览地址是短期 Preview Artifact 地址，不等同于正式发布地址。

首次使用建议进入智能体将要工作的项目目录，直接运行 `wp skill install`，然后选择 `2. 项目`。项目级安装会进入项目根目录下的 `.agents/skills/web-presentation`，全局安装会进入 `~/.agents/skills/web-presentation`，不是安装到 Python 包目录。安装后重新加载智能体窗口或新建会话。

Skill 与 CLI 一起发布，但使用独立版本。`wp skill status` 会识别缺失、过期、较新、不兼容、用户修改和未受管理等状态；普通升级不会覆盖用户修改，`--force` 会先保留同级备份。CLI 升级不会隐式改写已安装 Skill，需要重新运行 `wp skill install` 完成同步。若此前版本曾向 `.claude/skills`、`.mimocode/skills`、`~/.config/mimocode/skills` 或 `.workbuddy/skills` 安装过副本，升级后请手动移除这些旧目录，统一使用 `.agents/skills`。

当前源码版本关系：CLI `0.4.3` 内置 `web-presentation` Skill `1.4.9`，Skill 兼容范围为 `>=0.4.2,<0.5.0`。升级 CLI 后需重新运行 `wp skill install` 同步原安装范围；Doctor 会展示安装原因、实际版本和修复命令。构建时会把版本关系与规范化内容 SHA-256 写入 manifest。

`wp skill export` 生成的标准 ZIP 可用于支持本地上传的产品；CLI 不从 URL 或第三方仓库下载 Skill。

## 复制给智能体：安装 CLI 和 Skill

把下面这段发给当前智能体。它只负责安装 CLI 和 Skill；登录由安装后的 Skill 指引：

```text
请帮我安装 Web Presentation 的官方 `wp` CLI 和它内置的 `web-presentation` Skill。CLI 项目与使用说明：https://github.com/LLMxPM/web-presentation-cli 。正常安装使用 PyPI 包，不要默认克隆源码仓库。

先确认当前环境有 Python 3.11+，检查 `wp` 是否已安装；未安装时优先运行 `uv tool install web-presentation-cli`，再用 `wp --version` 验证。已安装时不要擅自升级或降级。

CLI 可用后，立即在当前项目运行 `wp skill install --scope project`；不要在安装 Skill 之前配置登录或工作空间。随后运行 `wp skill status --scope project` 验证。遇到覆盖、强制安装或降级时先停下确认。安装成功后告诉我重新加载智能体或新建会话，后续登录和工作空间配置由 `web-presentation` Skill 指引。
```

安装成功并重新加载后，可以对智能体说：`请使用 $web-presentation 完成首次登录和工作空间配置。`

更完整的人工操作步骤和排障说明见 [CLI 与 Agent Skill 安装指南](https://github.com/LLMxPM/web-presentation-cli/blob/master/docs/getting-started.md)。

## 常用操作

```bash
wp system health
wp project list
wp project configuration get <project_id>
wp --json project slideshow get <project_id>
wp --json project slideshow update <project_id> --slideshow-file .tmp/web-presentation/slideshow.json --idempotency-key <key>
wp --json project route update <project_id> --edit-file .tmp/web-presentation/route-edits.json --idempotency-key <key>
wp page list --project-id <project_id>
wp page dependencies <page_id>
wp component list --scope suggested --project-id <project_id>
wp --json asset list --type model3d
wp asset content get <asset_id>
wp asset replace <asset_id> .tmp/web-presentation/product-v2.glb --expected-file-hash <current_file_hash> --idempotency-key <key>
wp asset download <asset_id> --output .tmp/web-presentation/product.glb
wp theme list
wp style list
wp job wait <job_id>
```

复杂写入参数使用 `--payload-file`、`--edits-file`、`--content-file`、`--route-file` 和 `--ids-file`。CLI 支持按已知任务 ID 下载构建产物；发起构建、Agent 运行、图片能力、Restore 和 MCP 不属于当前 CLI。

叶子命令的 `--help` 会从当前 Profile 的 Backend `/openapi.json` 加载请求参数和完整 Schema；契约获取或解析失败时不输出部分帮助，stderr 输出具体错误并退出 1，不缓存 Schema。

写入命令支持 `--idempotency-key <key>`；网络超时后需要重放同一业务请求时复用原 key，不要把同一个 key 用于不同请求。


### 0.4.3 行为变更（内置 Skill 1.4.9）

- 重构 `web-presentation` Skill 为“内容与设计创作参考 + 平台与执行参考”双层渐进披露结构，保持入口 `SKILL.md` 精炼。
- 新增 `storytelling-and-structure.md`、`visual-design-and-layout.md`、`visual-expression-and-critique.md`，覆盖场景定调、Storyboard、结论化标题、设计系统与 60-30-10 配色、反“AI 模板味”底线、8 套固定画布版式原型、信息视觉化选型（补齐 `DataTable.v1` 与高级按需 `Connector.v1`）、动效节奏及 6 维截图审稿与两轮精修闭环。
- 页码按 Runtime 路由目录解析，补充路由改动后目录/页码/导航页需主动重截的指引；统一清理已失效的 `AssetModel.v3` / `useAudioCue.v2` 版本漂移（对齐 `AssetModel.v1` / `useAudioCue.v1`）以及过时的 `slideshow.audio` 阶段门禁描述；Skill 兼容范围仍为 `>=0.4.2,<0.5.0`。

### 0.4.2 行为变更

- 新增 `wp page version list/get/export/diff/snapshot`，用 `page_id` 与 `version_no` 定位历史版本；导出原子写入且默认拒绝覆盖，快照只标记已有版本不新增版本。
- `wp preview get --page-id <id> --version <n>` 走历史版本预览接口，与项目目标或 `--route` 混用时在发请求前报错；旧 Backend 缺少该路由时明确报不可用，不静默回退当前版本。
- 原 `1.4.8` 起同步页面版本命令与历史预览用法；现 Skill `1.4.9` 仍要求 CLI `>=0.4.2,<0.5.0`。

### 0.4.1 行为变更

- 放映切换 schema 4，只提供 manual/timer/scene_end 与完成后停留，删除旧字段和任意时刻截图参数。
- 截图增加独立静态任务 --job/--no-wait/--job-id，结果区分 ready/pending/unavailable/skipped/failed；历史内容仍不刷新最新截图。
- 删除音频阶段门禁；支持 Scene、模型片段句柄、显式媒体任务与交互音效契约。真实发声、多窗口、WebGL 与创作联调由主仓 C3 验收。

### 0.4.0 行为变更

- 支持音频资源、项目旁白与 cue 配置，以及放映路由和媒体模式的读取与修改；能力受目标 Backend 的声明约束。
- 补充历史截图、构建产物下载与时间轴截图命令，页面及组件变更结果保留截图描述和候选恢复入口。
- 字体、字体族和主题配置命令纳入正式版本；内置 Skill `1.4.6` 同步 Motion、音频、字体与主题工作流，要求 CLI `>=0.4.0,<0.5.0`。

### 0.3.5 行为变更

- 新增字体管理命令：`wp font list/get/register/update`，支持按字体面（Font Face）查询、注册已上传字体资源、修改显示名称/粗细/样式；`wp font family list/get/rename`，支持查询预设系统字体族与工作空间自定义字体族，重命名族显示名称。
- 增强主题配置支持：`wp theme create` 与 `wp theme update` 支持通过 `--payload-file` 传入品牌 Logo、反色 Logo、项目图标及标题/正文/代码三槽字体槽位（preset 与 family_id）；保持省略字段与显式 null 清空语义的无损传递。
- `wp theme get` 详情输出表格增强，补充品牌 Logo、反色 Logo、项目图标及各槽位字体来源。
- 内置 Skill `1.4.4` 修正字体注册参数、预设发现与 Runtime 字体资源用法；真实渲染和独立构建联合验收仍待完成。

### 0.3.4 行为变更

- 页面和组件 `validate` 省略 `--mode` 时按 `--source-file` / `--edits-file` 自动选择 `content` / `edits`；无文件时使用 `current`。显式模式与文件不匹配、同时提供两种文件或空编辑数组时直接报错，避免静默忽略候选输入。
- 新增 `project route add <project_id> --page-id <page_id> --route <segment> [--parent <group>]`，保留已有节点及原始放映覆盖；默认追加，也可指定 `--order`、`--hidden`。相同挂载重复执行不写入；不同绑定冲突会失败。`route update` 只编辑已有节点，新增分组或整树编排使用 `route replace`。这些操作仍通过整树写回实现，同一项目不要并发改路由。
- `asset upload --overwrite` 显式启用通用同名覆盖，服务端优先匹配原始文件名，再匹配逻辑名；不携带版本基线。需要并发保护时使用按 ID 的 `asset replace --expected-file-hash`；`model3d` 不允许通用覆盖。重名错误会给出两个恢复入口。
- Doctor 的 Skill 警告同时提供中文原因、安装/内置版本、完整路径和对应范围的修复命令；长路径和命令在表格外折行显示。
- 内置 Skill `1.4.2` 同步上述入口、音量与 cue 能力门禁、候选模式和音频帮助中完整嵌套 Schema 的读取方式。

### 0.3.2 行为变更

资源命令支持三维模型：`--type` 新增 `model3d`，`asset upload` 可上传自包含 GLB；新增 `asset replace`，按资源 ID 携带当前 `file_hash` 基线和幂等键替换文件；新增 `asset download`，下载当前或指定 `hash` 的原始二进制文件。`--json asset list` 为三维资源补充 `format`、`scene_count`、`camera_count` 和 `animation_count` 摘要，完整分析元数据仍通过 `asset get` 读取。内置 Skill `1.3.4` 同步三维资源工作流与静态姿态、相机互斥、动态资源名构建约束。

### 0.3.1 行为变更

`wp component list` 表格新增「引用路径」列，未发布组件显示 `未发布`；`--json` 的组件列表与建议组件投影新增 `import_path` 与 `import_statement` 字段，取自 Backend 返回，供页面源码直接拼接 `@workspace-components/<code>/v/<version_no>` 别名。内置 Skill `1.3.2` 同步补充工作空间组件的版本化引用契约，禁止引用草稿、自增 ID 或本地相对路径。

### 0.3.0 行为变更

`--json` 现在输出面向 Agent 的稳定字段投影；`--raw` 输出完整 Backend 原始 JSON，二者不能同时使用。Project、Page、Component、Asset、Theme、Style、Validation 和 Preview 命令按场景区分列表、详情、源码和诊断字段；成功响应不再注入 `_client` 元数据。预览地址通过 `wp preview get` 获取，属于短期 Preview Artifact。

### 0.2.1 行为变更

契约叶子帮助失败立即退出 1；`--json` 错误输出在 stderr。Doctor 独立检查全部已注册 OpenAPI 契约，存在 error 时退出 1，仅 warning 仍退出 0。自动化必须检查退出码。顶层与本地配置帮助仍可离线使用。

平台须先部署 `/openapi.json` 网关修复，再升级 CLI。升级后运行 `wp skill install --help`，按原安装目标执行安装/更新，并用 `wp doctor` 确认内置和已安装 Skill 版本；多页流程、路由交付和主题示例见 Skill references。
