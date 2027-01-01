<p align="center">
  <img src="public/images/gpu.png" alt="算力下乡 · 带着爱心来串门的像素显卡" width="240">
</p>

<h1 align="center">算力下乡 · 赛博扶贫（官方网站）</h1>

<p align="center"><strong>显卡不摸鱼，算力来串门。</strong></p>

<p align="center"><a href="https://mutualgrid.online">mutualgrid.online</a> · <a href="https://github.com/wanhenger/suanli-xiaxiang">算力下乡主仓库</a> · <a href="https://github.com/wanhenger/suanli-xiaxiang/tree/main/web">网站源码 web/</a></p>

> **算力下乡** 是 [小白龙 Mars](https://github.com/wanhenger) 在抖音发起的一场志愿互助：把闲着的算力、时间和经验，用在真实的开发问题上。
> 主仓库在 **[wanhenger/suanli-xiaxiang](https://github.com/wanhenger/suanli-xiaxiang)** —— 求助、贡献登记、志愿者荣誉墙和规则都以主仓库为准。
> **`web/` 目录是「算力下乡」的官方网站**（[mutualgrid.online](https://mutualgrid.online)）：它把主仓库的求助摆到一个更直观、能按状态筛选的页面上，让「谁在求助、谁在帮」一目了然。网站由 [kindredzhang](https://github.com/kindredzhang) 主导开发和维护，欢迎一起提 PR。

## 跟主仓库的关系

**求助、认领、进度、贡献记录统一使用主仓库的数据。** 网站只负责把主仓库里已有的信息展示得更方便、更直观，不再另外维护一份记录。

| | 是什么 | 去哪儿 |
| --- | --- | --- |
| **主仓库** | 算力下乡（[wanhenger/suanli-xiaxiang](https://github.com/wanhenger/suanli-xiaxiang)） | 求助帖、认领评论、进度更新、贡献登记、荣誉墙的唯一来源 |
| **`web/`（本目录）** | 官方网站「求助墙」 | 只读展示主仓库的 `[求助]` Issue，并链接到原帖 |

网站上的入口都跳回主仓库：

- **发起求助** → 主仓库的[项目求助表单](https://github.com/wanhenger/suanli-xiaxiang/issues/new?template=project-help.yml)
- **认领 / 评论 / 更新进度** → 点进对应 Issue 原帖，在 GitHub 上完成
- **登记贡献** → 主仓库的[贡献登记表](https://github.com/wanhenger/suanli-xiaxiang/issues/new?template=contribution.yml)
- **贡献成果** → 主仓库的[全体贡献汇总](https://github.com/wanhenger/suanli-xiaxiang/blob/main/贡献成果汇总.md)和[志愿者荣誉墙](https://github.com/wanhenger/suanli-xiaxiang/blob/main/志愿者荣誉墙.md)

## 功能（v1 · 只读求助墙）

| 功能 | 说明 |
| --- | --- |
| 求助墙 | 按创建时间倒序，默认显示「求援中」。没有求援时可点「查看全部」。展开「新手指南」可查看认领和交付步骤 |
| 卡片内容 | 展示项目、求助标题、希望得到的帮助（未填时用问题摘要）、名额、作者、原帖编号与评论数 |
| 求助详情 | 展示求助模板的三段：问题 / 复现步骤、环境和已尝试的方法 / 希望得到什么帮助；读取原帖的一级评论只读展示 |
| 原帖入口 | 卡片和详情页都有「原帖 #N / 看原帖 / 去原帖认领 / 评论 / 更新进度」，一律指向主仓库对应 Issue |
| 主仓库入口 | 导航栏「发起求助 / 登记贡献 / 贡献成果」和右上角「主仓库」；首页底部主仓库卡片 + 「给主仓库求 Star」按钮 |
| 两种来源 | 主仓库 Issue 标「主仓库 Issue」；网站早期数据库里已有的站内登记标「站内登记」，只读保留、一并展示（见下文「数据来源」） |
| 加入群聊 | 首页底部卡片「群聊」一行 → `#join` 页：官方抖音群（2 群活跃，1 群已满员保留标注）/ QQ 群各一张卡片（二维码、群名、群号复制、进群方式）。群名、群号、二维码、有效期集中在 `src/lib/groups.ts`，改群只改这里；抖音群二维码有有效期（2 群到 2027-01-07），过期后页面自动变灰并提示改搜群号；`full: true` 的群显示「已满员」徽标和遮罩、不再引导加入 |

**v1 不直接写入 GitHub**：站内登记、评论、改状态的写入接口已停用（返回 `405 READ_ONLY`），发起求助等操作都在主仓库完成。

技术栈：**Next.js 16 (App Router, React 19) · GitHub REST API（只读，匿名 60 次/小时，可配 `GITHUB_TOKEN` 提高额度） · Postgres（仅早期站内登记与登录表，见下）**

## 快速开始

```bash
npm install
cp .env.example .env.local   # 按需填写下面的环境变量

npm run dev   # http://127.0.0.1:3100
```

**只读求助墙**本身不需要任何环境变量就能跑（匿名调 GitHub 公开 API）。

### 环境变量（`.env.example`）

| 变量 | 说明 |
| --- | --- |
| `GITHUB_TOKEN` | 可选。GitHub 只读 token（无需任何权限的 PAT 即可），把 GitHub API 限额从匿名 60 次/小时提到 5000 次/小时；不配也能跑 |
| `DATABASE_URL` | 可选。Postgres 直连串，只用来读取网站早期的站内登记（`requests` / `comments`）。不配时只展示主仓库 Issue |

旧版的 GitHub OAuth 登录、本地模拟登录、站内写入接口已在 v1 移除（登录表和旧的 `requests` / `comments` 数据表保留在数据库里，供「站内登记」只读展示）。

## 目录结构

```
web/                      ← 本目录（主仓库的 web/）
├── src/
│   ├── app/
│   │   ├── layout.tsx            根布局（引入 od-layout.css / design.css / pages.css）
│   │   ├── page.tsx              入口 → <AppClient />
│   │   ├── od-layout.css         设计稿的 OD layout primitives（@layer od-layout）
│   │   ├── design.css            设计稿 style.css（原样搬入）
│   │   ├── pages.css             设计稿 pageStyle + 双来源卡片/详情/只读提示样式
│   │   └── api/
│   │       ├── requests/route.ts               GET 求助墙列表（主仓库 Issue + 站内登记）；POST 已停用 405
│   │       ├── requests/[id]/route.ts          GET 单条详情（gh-<编号> / site-<id>）；PATCH 已停用 405
│   │       └── requests/[id]/comments/route.ts POST 已停用 405
│   ├── components/
│   │   ├── AppClient.tsx          客户端主组件：hash 路由（#home / #a/<id> / #join）+ 求助墙 + 详情/原帖评论（只读）
│   │   ├── JoinGroups.tsx         加入群聊页（#join）：官方抖音群 / QQ 群卡片、复制群号、二维码有效期提示
│   │   ├── Icon.tsx               线性图标 + 像素头像
│   │   └── time.ts                「刚刚 / N 分钟前 / N 小时前」
│   └── lib/
│       ├── repo.ts                主仓库地址与入口常量（求助表单 / 贡献登记 / 汇总 / 荣誉墙）
│       ├── groups.ts              官方群聊配置：群名 / 群号 / 二维码 / 有效期 / 满员标记 + 过期判断
│       ├── github-issues.ts       主仓库 Issue → 求助：模板解析、状态映射、30~60s 内存/ISR 缓存
│       ├── feed.ts                两种来源合并：主仓库 Issue（主）+ 站内登记（历史只读）
│       ├── wall.ts                求助墙状态筛选、分页和卡片摘要
│       ├── requests.ts            站内登记只读数据访问（Postgres）
│       ├── db.ts                  pg Pool（仅站内登记用；没有 DATABASE_URL 时站内登记部分自动跳过）
│       ├── validation.ts          GitHub 链接 / owner-repo 解析（解析求助模板的「项目链接」）
│       └── types.ts               状态、来源、HelpRequest 类型
├── supabase/
│   ├── config.jsonc               supabase init 生成（本地栈配置）
│   └── migrations/
│       ├── 0001_init.sql          Better Auth 4 表 + requests + comments（历史）
│       └── 0002_issue_optional.sql  issue_url / issue_number 改可空
├── scripts/migrate.mjs            应用 migrations/*.sql（_migrations 表记录，幂等）
├── public/images/                 logo.svg github.svg gpu.png meadow.png
├── .env.example
└── README.md
```

## 数据来源与规则

### 主仓库 `[求助]` Issue → 卡片

- 只取主仓库里**不是 PR**、标题以 `[求助]` 开头的 Issue（大小写、全半角按原样匹配 `[求助]`）。
- 项目（`repo`）来自求助模板第一栏「项目或原 Issue 链接」里的 GitHub 链接，归一化成 `owner/repo`；解析不到就留空，卡片显示「未填项目链接」。
- 摘要（`summary`）取模板「你卡在哪里？」；详情页另展示「复现步骤、环境和已尝试的方法」和「希望得到什么帮助？」。`_No response_` 视为空。
- 开放且名额已满的求助显示**已对接**，其他开放求助保留**求援中**。已关闭的求助不再提供认领入口。
- 服务端按 GitHub 响应头中的下一页链接逐页读取，每次最多 100 条。即使一整页都是 PR 或普通讨论，也会继续查后面的求助。按 Issue 编号和评论 ID 分别去重。
- 求助墙先筛选后分页，每页 6 条。切换筛选或点击「我想搭把手」都会回到所选状态的第一页。进入详情页再读取原帖评论，每页展示 10 条。认领、回复和更新进度请回原帖。
- 列表和评论各缓存 60 秒。并发访问共用同一次读取。中途加载失败会保留本次已读的内容，提示用户查看原帖或刷新重试，不会把缺页的结果缓存为完整记录。
- 在 `web/` 运行 `npm test` 可离线验证跨页筛选、去重、限流和重试。

### 认领与释放

到 GitHub 原帖发新评论，第一行单独写 `/认领`，第二行写明分工。名单上出现自己再开工。默认 2 人，每单可选 1 至 3 人。满员不排队。72 小时内可另发 `/续领`、`/释放` 或 `/完成`。普通留言照常开放。[详细规则](https://github.com/wanhenger/suanli-xiaxiang/blob/main/CONTRIBUTING.md#先确认分工再开工)

主仓库用同一条串行统计工作流运行 `python3 -B -m scripts.claims`。每次扫描完整评论并按 ID 处理未消费的指令，满员时也会记录已处理到的位置。主仓库的 [公开名额记录](https://github.com/wanhenger/suanli-xiaxiang/blob/main/data/claims.json) 和 [认领看板](https://github.com/wanhenger/suanli-xiaxiang/blob/main/认领看板.md) 在同一次提交中更新。请勿手动重置进度。

官网从主仓库一次读取全部名额，服务端缓存 60 秒。名单缺失、评论数量尚未同步或详情页只读到部分评论时显示核对中。网站不接收代发评论的凭据，也不自动申请。看板刷新前，已到期名额按时间失效。使用 `npm test` 运行网页测试。

### 两种来源的标识

| 来源 | id | 卡片标签 | 详情页 |
| --- | --- | --- | --- |
| 主仓库 `[求助]` Issue | `gh-<Issue 编号>` | 蓝色「主仓库 Issue」+ `#编号` | 去原帖认领 / 评论 / 更新进度 |
| 站内早期登记（Postgres `requests` 表） | `site-<id>` | 灰色「站内登记」 | 只读提示；不提供站内写入 |

以后若恢复站内直接写入（比如接 GitHub App 把站内提交转成主仓库 Issue），可以在这个双来源结构上继续加。

## API

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/requests` | `{requests, sourceError, githubCount, siteCount}`：主仓库 `[求助]` Issue + 站内登记，新的在前 |
| POST | `/api/requests` | `405 READ_ONLY` + 主仓库求助表单地址 |
| GET | `/api/requests/gh-<n>` | 主仓库 Issue 详情（含一级评论，只读） |
| GET | `/api/requests/site-<id>` | 站内登记详情（含评论） |
| PATCH | `/api/requests/:id` | `405 READ_ONLY`：改状态请回主仓库原帖 |
| POST | `/api/requests/:id/comments` | `405 READ_ONLY`：评论 / 认领请回主仓库原帖 |

## 线上部署（Vercel + mutualgrid.online）

- **生产站点**：<https://mutualgrid.online>（`www.mutualgrid.online` 同）
- **Vercel** 项目 `kindred-works/suanli-gongshe` 绑定 mutualgrid.online。按 [#19 的部署记录](https://github.com/wanhenger/suanli-xiaxiang/pull/19)，由 `kindredzhang/suanli-xiaxiang` 的 `main` 分支、`web/` 目录同步上线。网站始终读取 `wanhenger/suanli-xiaxiang` 的求助与认领记录。
- **环境变量**：v1 只读求助墙**不依赖**环境变量即可上线（匿名 GitHub API 60 次/小时）。建议在 Vercel 配 `GITHUB_TOKEN`（无权限只读 PAT）把限额提到 5000 次/小时；`DATABASE_URL` 可保留（用于读取早期站内登记）也可以移除；其余旧变量（GitHub OAuth / Better Auth / Supabase key）已无用处，可以从 Vercel 删掉

### 踩过的坑（别再踩）

1. **`DATABASE_URL` 用 Supabase 的 Transaction pooler（端口 6543）**，不要用 Session pooler（5432）。session pooler 的 pool_size 只有 15，Vercel lambda 冻结后连接不释放 → `EMAXCONNSESSION max clients reached in session mode`。`src/lib/db.ts` 在 serverless 下用 `max: 1` + `allowExitOnIdle: true`。
2. **`vercel env add` / `vercel ls` 在本机要带代理**：`HTTPS_PROXY=http://127.0.0.1:7890 HTTP_PROXY=http://127.0.0.1:7890 NO_PROXY=localhost,127.0.0.1`。
3. **`npx tsc --noEmit` 只是类型检查**；改完要重新部署才会生效。

## 设计与视觉

沿用 OpenDesign 产出的设计稿 v1，三段 CSS 原样搬进 `src/app/{od-layout,design,pages}.css`（没有换 Tailwind，保证视觉 1:1），v1 只读改造只追加了少量样式：

- **主色**：薄荷绿 `#098653`（主按钮）/ `#effbf5`（首屏底色）/ `#e0f7eb`（浅绿高亮），深墨绿文字 `#122420`，白卡片 + 细边框 `#dfe6e3`
- **像素风**：首屏右侧的像素显卡插画 `public/images/gpu.png`（带着爱心来串门）、草地远景 `meadow.png`、像素头像（`Icon.tsx` 里 9 个 16×16 调色板头像，按用户 login 稳定取一个）
- **首屏** 保留「**显卡不摸鱼，算力来串门。**」和像素显卡。「我想搭把手」定位到求助墙并选中「求援中」，「我需要帮助」打开主仓库求助表单。
- **版式**：`wrap` 容器 `min(1200px, 100% - edge*2)`；求助墙卡片桌面 3 列 → 平板 2 列 → 手机 1 列；手机端（≤767px）header 变两行、hero 居中、按钮撑满
- **字体**：中文走 `PingFang SC / Microsoft YaHei / Noto Sans CJK`，拉丁字母走系统 UI 字体
- **动效**：统一 `--time: 180ms ease-out`；卡片 hover 轻抬；`prefers-reduced-motion` 下全部关掉
- **路由**：hash 路由 `#home` `#a/<id>`（`id` 为 `gh-<编号>` 或 `site-<id>`）
- **加入群聊页**：`#join`（首页底部卡片「群聊」进入）——卡片并排（手机单列）：抖音 2 群、QQ 群是活跃群（平台标签 + 群名、220px 二维码、进群说明、群号 + 复制按钮、抖音码有效期提示），抖音 1 群已满员，保留卡片但虚线灰化、显示「已满员」徽标与遮罩、不放复制按钮；二维码图片 `public/images/douyin-group-2.png`（当前活跃）、`douyin-group.png`（1 群，满员保留）、`qq-group.png`，都已裁成纯码、保留白边（420×420）；底部「群满了 / 码失效了？」兜底卡片链到发起求助与主仓库
- **主仓库卡片**：求助墙下方一张「算力下乡 · 赛博扶贫」卡片（`#source`）—— **主仓库** `wanhenger/suanli-xiaxiang` 排第一 + **官网站点** `mutualgrid.online` 排第二 + **贡献** 登记贡献 / 全体贡献汇总 / 志愿者荣誉墙，右边黑色「给主仓库求 Star」按钮指向主仓库

首页首屏长这样（显卡 logo 就是上面那张 `public/images/gpu.png`）：

| 桌面 | 手机 |
| --- | --- |
| ![首页桌面版](docs/screenshot-home-desktop.png) | ![首页手机版](docs/screenshot-home-mobile.png) |

> 截图放在 `docs/`：`screenshot-home-desktop.png`（1440 宽，首页 + 求助墙）、`screenshot-home-mobile.png`（390 宽）、`screenshot-detail.png`（求助详情页，如 #9）、`screenshot-join.png`（加入群聊页 #join）。

设计稿来源：OpenDesign + Pi + GPT-6.3 Astra high 产出

## 共同开发 / 参与贡献

> 先提醒一句：**「算力下乡」的主仓库就是 [wanhenger/suanli-xiaxiang](https://github.com/wanhenger/suanli-xiaxiang)**，网站代码在它下面的 `web/` 目录。
> 想求助、想登记贡献、想上志愿者荣誉墙、想看规则 —— 都请去主仓库。`web/` 只做「官方网站 · 求助墙」这一件事，别让志愿者的力量分散。

欢迎一起把这个官网做得更好用。参与方式：

1. **用起来**：去 <https://mutualgrid.online> 看看谁在求助，点进原帖帮一把。
2. **给主仓库点 Star**：去 [wanhenger/suanli-xiaxiang](https://github.com/wanhenger/suanli-xiaxiang) 点个 Star，这是对发起人和志愿者最直接的支持。
3. **提 Issue**：网站的 bug、想法、体验问题可以在主仓库开 GitHub Issue（[新建 Issue](https://github.com/wanhenger/suanli-xiaxiang/issues/new)），标题加 `[官网]` 前缀方便区分，最好说清复现步骤或使用场景；**关于求助内容/贡献登记的，请按主仓库模板走**。
4. **提 PR**：
   - Fork 主仓库 → 从 `main` 切一个分支（如 `web/feat-xxx`、`web/fix-xxx`）
   - `cd web` 后按「快速开始」跑起来（`npm install` → `npm run dev`）
   - 改动尽量小而聚焦，一个 PR 只做一件事；提交前跑 `npx tsc --noEmit`（有 lint 脚本的话也跑一下）
   - PR 描述里写清楚：改了什么、为什么、怎么验证的；有界面改动的附一张截图
5. **开发约定**：
   - 只改 `web/` 目录，不要动主仓库根目录的统计脚本、志愿者档案和汇总文件
   - 样式沿用 `design.css` / `pages.css` 里的 CSS 变量与类名，不引入 UI 框架
   - 求助数据以主仓库 `[求助]` Issue 为准，不要再往站内数据库写求助 / 评论
   - 不提交 `.env.local`、`.vercel/` 等本地文件（已在 `.gitignore`）
6. **交流**：可以直接在主仓库 GitHub Issue / PR 里讨论。

## 致谢

- **算力下乡** 主仓库：[wanhenger/suanli-xiaxiang](https://github.com/wanhenger/suanli-xiaxiang)，发起人小白龙 Mars
- 网站初版作者：[kindredzhang](https://github.com/kindredzhang)（网站代码原本独立在 `kindredzhang/suanli-gongshe`，2026-12 并入主仓库 `web/`，保留完整提交记录与署名）
- 设计稿：OpenDesign + Pi + GPT-6.3 Astra（high）产出
- 像素显卡 / 草地 / 头像：设计稿自带素材
- 技术栈：[Next.js](https://nextjs.org) · [Vercel](https://vercel.com)
