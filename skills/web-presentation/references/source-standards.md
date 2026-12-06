# 页面源码规范

本参考保留稳定的页面代码判断，适用于通过 `wp` 创建或编辑页面源码。执行具体任务前仍需运行 `wp standards page`，以当前 Backend 返回的公开约束为准。

## 通用源码契约

- `page_content` 必须是完整、可运行的 Vue 3 SFC，不是 HTML 片段、Markdown、JSON 或解释文字。
- 优先使用 `<script setup lang="ts">`、Composition API、顶层静态 import、Vue 响应式能力和 Tailwind 语义类。
- 不使用 Node API、服务端文件系统 API、远程脚本、未声明依赖、全局副作用或运行时动态 `import()`。
- 只能引用平台真实返回的版本化 Runtime Kit 能力、已发布工作空间组件、可见工作空间资源和自身代码。
- Tailwind class 必须以完整静态字符串出现在模板、脚本常量或顶层枚举映射中；禁止 `text-${tone}`、`from-${color}` 等运行时拼接。Arbitrary value 也要以完整静态类出现在源码中。

## 工作空间组件引用契约

- 页面源码引用工作空间组件时，统一使用已发布组件的版本化别名：
  ```ts
  import <ImportName> from '@workspace-components/<component_code>/v/<version_no>'
  ```
- 约束说明：
  - 路径中的编码必须是组件业务编码 `code`（如 `CMP20260503001`），不能使用自增 ID、本地相对路径或 `@/` 别名；
  - 版本号必须是当前大于 0 的正式发布版本 `current_version_no`，未发布或草稿状态的组件不可在页面中引用；
  - 导入标识符优先使用组件元数据中的 `import_name`（或展示名 PascalCase）；
  - 可直接通过 `wp component get <component_id>` 或 `wp component list` 查询已发布的 `import_path` 与 `import_statement`。

## 画布和布局

- 页面根部优先使用项目建议的已发布页面组件，其次是工作空间已发布页面组件，最后才是版本化 `DefaultContainer`。
- `DefaultContainer` 只提供真实画布宽高、定位上下文和裁剪，不是默认封面、内容页、卡片或页脚模板。
- 先规划整页标题区、主体区和辅助区，再实现具体元素；不要按网页文档的自然流从标题一路追加内容。
- 主要内容、分栏、卡片、图表、图片和公式必须有明确的宽高上下文、布局约束和 overflow 策略；依赖 `h-full` 的子元素必须有明确父级高度。
- 不用 `100vh`、`100vw`、页面滚动、`transform: scale` 或 `zoom` 逃避画布约束。固定高度和 `flex-1` 必须服务于已规划区域。
- 复杂性来自层级、比例、留白和信息关系，而不是无意义的渐变、阴影、圆角和装饰。

## 内容表达

- 每页围绕一个主要信息；标题尽量结论化，内容按阅读动线组织。
- 真实数字、事实、引用、Logo、客户名和资源名只能来自用户材料或 CLI 真实结果；精简文案不得改变条件、时间范围或不确定性，图形与数字保持一致。资料不足时说明缺口，占位只用于草稿或用户要求的待填项，不作为正式内容交付。
- 最终可见文字应服务于观众理解、必要操作或用户指定的表达；不主动添加无关的创作、实现、调试或预览说明。技术教学、必要操作指引和真实业务状态可以保留，不能按“循环播放”等关键词机械删除。
- 标题、标签、指标和短语列表默认不加句末句号，叙述正文正常使用标点，单句正文也可保留句号；保留语义性标点及忠实引用，遵循明确的用户或项目文案风格。详细规则和示例以 `wp standards page` 返回的当前规范为准。
- 检查依赖组件默认值、预览样例、图表和图片中的文字，避免样例泄漏与装饰性假信息；交互应真实可用，核心信息在截图和静态导出中仍需可读。
- 为长标题、长正文、缺图、空数据、加载和错误准备可读状态；不要让默认内容只在理想短文案下成立。
- 表格、时间线、密集数据、目录和长文可以有意顶部对齐；普通主体面板和稀疏卡片应在自己的区域内上下平衡。

## 内容渲染

图片、音频、数学公式、数据图表、流程图、表格、DOM 连线和三维模型优先交给对应 Runtime Kit 组件渲染，选型、美化与直接内容示例见 [信息视觉化与平台媒介选型](./visual-expression-and-critique.md#信息视觉化与平台媒介选型) 和 [资源与设计系统](./design-system-and-assets.md)；页面不自行初始化 ECharts、KaTeX、Mermaid、Three.js 或音频引擎。

- **三维模型（`AssetModel.v1`）**：只引用工作空间 active `model3d`（自包含 GLB）真实 `name`，不传 URL/路径/GLB 文本/base64。先读模型元数据与当前契约，`cameraIndex` 与成对 `cameraPosition`/`cameraTarget` 互斥；容器须用完整静态 class 声明明确宽高。片段播放通过非交互默认实例的 `ref.getHandle()` 交 `usePageScene.v1`，见 [Motion 创作](./motion-authoring.md)。
- **音频与音效（`AssetAudio.v1` / `useAudioCue.v1`）**：只引用 active `audio` 资源真实 `name`；`purpose="content"` 手动播放，`narration` 交 `createSceneMediaTask.v1` 接管（不写 `autoplay`、不 `loop`），每页最多一个自动发声主媒体；交互音效只用 `useAudioCue.v1` 的 `interaction.*` key。
- **依赖收集与资源解析**：`Icon`、`AssetImage`、`AssetVideo`、`AssetAudio`、`AssetModel` 的 `name` 优先用字面量或顶层静态枚举；确需动态名称时候选必须均为当前工作空间 active 资源，并在项目 `build_extra_assets_json.asset_names` 中补齐。普通 URL 用 `useAssetSrc`、背景用 `useAssetBackground`（props 资源名传 getter）；完整细节以 `wp standards page` 为准。

## 主题、字体与 Token

Runtime 主题语义颜色键是：

`primary`、`secondary`、`invert`、`background`、`background-subtle`、`background-invert`、`border`、`border-subtle`、`link`、`link-hover`、`link-visited`、`accent1` 至 `accent6`。

- `background-subtle` 是 Runtime 语义槽位，不是主题写入 Schema 的 `palette.background.subtle` 字段。
- 使用 `font-heading`、`font-body`、`font-code`。需要非主题字体时先 `wp font list`，再使用真实字体逻辑名和 `useAssetFontFamily`。
- 主题 Logo 优先使用版本化 `ThemeLogo`，只通过 `size` 控制等比高度；不要硬编码 Logo URL，通常也不要直接传 `width`、`height` 或 `fit`。
- 直接写 CSS 时只使用规范公开的 Runtime 桥接变量，例如 `--tw-color-text-primary`、`--tw-color-bg-default`、`--tw-color-bg-subtle`、`--tw-color-bg-invert`、`--tw-color-border-default`、`--tw-color-link-default`、`--tw-color-accent1`、`--tw-font-body`；不要猜测 `--color-*`。

## 页面上下文能力

页面需要页码、目录或导航数据时，用 Runtime Kit composable 读取数据，UI 由页面源码实现：

- `usePageSize`：当前真实画布宽高和 `pageStyle`；
- `useCurrentPage`：当前页码、总页数和标题；页码由 Runtime 按当前项目的路由目录解析，单页预览与截图按页面模块入口反查同一份目录，页面未挂路由或所在路由被隐藏时为 `0`。直接渲染 `currentPage` / `totalPages`，禁止 `currentPage > 0 ? currentPage : <常量>` 这类把序号烘进源码的兜底；要处理未挂载就用 `v-if="currentPage > 0"` 隐藏页码，而不是补常量；
- `useRouteCatalog`：路由目录数据；
- `usePageNavigation`：上下页/跳转控制；
- `useTheme`：高级场景读取主题 Logo 或样式。

这些能力不提供默认目录 UI、分页 UI、导航按钮、卡片或网页模板。真实 import path 必须来自 `wp runtime-kit list/get`，不得使用未带 `.vN` 的旧路径或 `@runtime-kit/internal/...`。

截图与封面上的页码、总页数和目录文字是捕获时快照：路由重排、新增、删除或隐藏都不会让平台把旧截图判为过期，改动路由后这些页需要主动重截，也不要据旧截图的页码反推源码有误再改写常量。

## 布局诊断的处理优先级

- `PAGE_RENDER_BOTTOM_OVERFLOW`：优先处理，表示固定画布底部可能裁切。
- `interior_gap`、`trailing_gap` 与 `sparse_top_aligned` 同时出现：检查 `mt-auto`、固定高度和顶部堆叠，通常改为局部垂直居中或重新规划容器。
- `empty_regions`：结合页面类型和构图判断；封面/章节页/海报式留白可能是有意的。
- `geometry_reliability=approximate`：旋转或 `clip-path` 只按外接矩形近似，必须结合截图判断。
- 正常多行正文、正常 `flex-wrap`、组合容器紧贴和有意装饰出血不要机械修复。
