<p align="center">
  <img src="assets/suanli-xiaxiang-banner.png" alt="算力下乡 · 赛博扶贫 · 志愿互助" width="100%">
</p>

# 算力下乡，赛博扶贫

**把闲着的算力、时间和经验，用在真实的开发问题上。**

这是我在抖音发起的一场志愿互助。我是小白龙 Mars。最开始，这事儿其实很简单：GitHub 上有些项目十来年还是 0 Star，维护者却一直在更新。我们想找几个这样的项目，帮他们补一个测试、修一个老问题，或者把一段没人讲清楚的文档写顺。哪怕只修一处，只要对方用得上，就值得做。

[**我有项目问题**](https://github.com/wanhenger/suanli-xiaxiang/issues/new?template=project-help.yml) · [**我想当志愿者**](https://github.com/wanhenger/suanli-xiaxiang/issues/new?template=community.yml) · [**看看谁需要帮忙**](https://github.com/wanhenger/suanli-xiaxiang/issues?q=is%3Aissue%20is%3Aopen%20%22%5B%E6%B1%82%E5%8A%A9%5D%22%20in%3Atitle)

[**登记我的贡献**](https://github.com/wanhenger/suanli-xiaxiang/issues/new?template=contribution.yml) · [**志愿者荣誉墙**](志愿者荣誉墙.md) · [**全体贡献汇总**](贡献成果汇总.md) · [**官方网站**](https://mutualgrid.online)

## 官方网站

[**看哪些求助还有名额**](认领看板.md) · 每单默认 2 人。到原帖发新评论，第一行单独写 `/认领`，第二行说明分工。**等看板出现自己的名字再开始**，避免大家同时做同一件事。

[**mutualgrid.online**](https://mutualgrid.online) 是算力下乡的官方网站，也是一个「线上求助墙」：它直接读取本仓库的 `[求助]` Issue，摆到一个可以按状态筛选、能看原帖评论的页面上，让「谁在求助、谁在帮」更直观。

- **求助墙的数据只有一份：本仓库的 Issue。** 在网站上看到的求助、评论都来自本仓库的 `[求助]` Issue；发起求助、认领、评论、更新进度也都回到本仓库的 Issue 里完成（网站 v1 只读展示，不另存一份记录）
- 网站上的「发起求助」跳到[项目求助表单](https://github.com/wanhenger/suanli-xiaxiang/issues/new?template=project-help.yml)，「登记贡献」跳到[贡献登记表](https://github.com/wanhenger/suanli-xiaxiang/issues/new?template=contribution.yml)，「贡献成果」跳到[全体贡献汇总](贡献成果汇总.md)
- 网站由 [kindredzhang](志愿者档案/kindredzhang.md) 主导开发和维护。网站源码和原始提交历史已通过 [#19](https://github.com/wanhenger/suanli-xiaxiang/pull/19) 并入 [`web/`](web/) 目录。
- 想一起改进网站：看 [`web/README.md`](web/README.md)；网站相关的问题可以在本仓库开 Issue，标题加 `[官网]` 前缀

## 我们现在做什么

除了给小开源项目搭把手，我们也想帮**算力、测试设备或代码审查人手不够的开发者**。你可以带一个公开仓库、一段最小复现，或一份想请人看看的 PR 来。志愿者可以审代码、补测试、验证某个系统上的构建，或者在自己能承担的范围里，帮忙跑一次实验。

有空十分钟也能参与：复现一个报错、留一条具体的审查意见，都算帮忙。不用捐卡、不用交账号，也不需要承诺长期值班。

## 已经帮过忙了？留下你的名字

[打开贡献登记表](https://github.com/wanhenger/suanli-xiaxiang/issues/new?template=contribution.yml)，贴上公开链接就行。**一批贡献只开一条 Issue**，可以每行贴一个 PR，也可以粘贴整张表格。没有 PR 的复现、测试和审查同样欢迎。

在原登记帖补充自己的上游 PR 链接，或在对应的求助帖下用提交 PR 的账号贴出完整链接。核对项目和账号后，[贡献汇总](贡献成果汇总.md)、个人页和[志愿者荣誉墙](志愿者荣誉墙.md)会自动刷新。同一份 PR 只计一次。想用昵称、选择不展示或分享故事，请看[参与指南](CONTRIBUTING.md)。

## 大家一起做成了什么

<!-- stats:start -->
算力下乡已有 **18 位志愿者**。其中 16 位参与了 **241 个上游项目**，向其中 197 个项目提交 **277 份 PR**，已有 **94 份获采纳**。其中 93 份已合并、1 份由维护者手动采纳，另有 114 份开放、69 份关闭未采纳。另记录了 53 项补丁、复现、测试与评审等贡献和[**5 项社区建设**](贡献成果汇总.md#社区建设)。[查看明细和统计说明](贡献成果汇总.md)
<!-- stats:end -->

| 项目 | 这次搭了什么手 | 进度 |
| --- | --- | --- |
| [PathPilot #1](https://github.com/Dreamcraft-F/PathPilot/pull/1) | 后台清理时，不再误删刚收藏或重新访问的路径；真正失效的路径仍可清理。核心及补充测试 14 项通过、100 轮交错验证通过；未做 Windows 真机验证。 | 已合并 |
| [agy-stickers #1](https://github.com/Vort3x-k/agy-stickers/pull/1) | 修好表情包重新打包时丢元数据的问题。维护者在 Windows 复核了构建一致性，5 项 CI 通过。 | 已合并 |
| [玄签 #1](https://github.com/yuanshuzi/xuanqian/pull/1) | 修正「今晚九点」「下午两点」等中文时间解析，让 4 组双语示例得到一致结果。 | 已合并 |
| [OmniForge #12](https://github.com/asny374/OmniForge/pull/12) | 修正底部任务栏状态，区分排队和执行，优先展示正在执行的任务。三个模拟场景验证通过，未做 Windows 真机验证。 | 已合并 |
| [BackupX #238](https://github.com/Awuqing/BackupX/pull/238) | 响应[社区求助](https://github.com/wanhenger/suanli-xiaxiang/issues/1)，实测文件与 SQLite 恢复，修复目录排除规则。[查看实测结果](https://github.com/wanhenger/suanli-xiaxiang/issues/1#issuecomment-8206527692) | 开放 |
| [BackupX #239](https://github.com/Awuqing/BackupX/pull/239) | 同一条求助下，[Fika](志愿者档案/zmk0520.md) 修正维护窗口时区、本机差异备份和外部符号链接处理，补上三组[回归验证](https://github.com/wanhenger/suanli-xiaxiang/issues/1#issuecomment-8206803012)。 | 开放 |
| [node-nhp #11](https://github.com/NexusTools/node-nhp/pull/11) | [joren1666-dev](志愿者档案/joren1666-dev.md) 复现了 [2014 年提出的问题](https://github.com/NexusTools/node-nhp/issues/3)，给 Express 补上模板引擎入口，并验证渲染后能释放文件监听器。 | 关闭未采纳 |
| [SkipFoundation #157](https://github.com/skiptools/skip-foundation/pull/157) | 修复 Swift 应用移植到安卓后，1 月 1 日到 2 月 1 日相差 31 天却算成 0 天的问题。单独测试转译后的天数计算，6 个时区的 7,308 组结果均与苹果 Foundation 一致。 | 开放 |
| [EQReply #5](https://github.com/li20240713/EQReply/pull/5) | [joren1666-dev](志愿者档案/joren1666-dev.md) 跟进[求助 #8](https://github.com/wanhenger/suanli-xiaxiang/issues/8#issuecomment-8208067689)，让长对话压缩时优先保留见面约定，约定放不下时保留进度以便重试。 | 已合并 |
| [TWS-Air3Pro-Compose #2](https://github.com/asny374/TWS-Air3Pro-Compose/pull/2) | [Yagami Light](志愿者档案/yagami-hue.md) 修复耳机开盖重连重复计数和多设备历史记录混用等问题，44 项单元测试通过。 | 已合并 |
| [《知知》第一集 #9](https://github.com/wanhenger/suanli-xiaxiang/issues/9) | [小白龙 Mars](志愿者档案/wanhenger.md) 核对画面、字幕与旁白，交付[逐段反馈和 16 镜试剪方案](https://github.com/wanhenger/suanli-xiaxiang/issues/9#issuecomment-8209099409)。 | 已反馈，待作者确认 |

## 怎么参加

**来求助：** [提交一个问题](https://github.com/wanhenger/suanli-xiaxiang/issues/new?template=project-help.yml)。贴公开项目链接，写清楚卡在哪、试过什么、希望别人帮哪一步。算力需求最好写出任务、预计用量，以及什么结果算跑通。只有仓库链接、还没确定想修哪一处？走[交流与协作](https://github.com/wanhenger/suanli-xiaxiang/issues/new?template=community.yml)，圈一个范围，比如文档、测试或一个操作流程。

**来搭把手**　[看名额与分工](认领看板.md)，在原帖用 `/认领`。认领保留 72 小时，期间可以另发评论续领或释放。按上游规则提交 PR 后，在原帖第一行写 `/完成`，下一行贴完整链接和验证结果。只想补充线索也可以直接回帖。[认领规则](CONTRIBUTING.md#先确认分工再开工)

## 下一步想试：给学生的真实项目搭把手

还有一件想试、但**还没正式开放**的事：如果大学生正在做一个自己主导的项目、研究原型或开源工具，已经推进到某一步，却因为用不起高算力设备而卡住，我们想看看能不能撮合志愿者，帮跑一次边界清楚的实验，或一起把方案做得更省算力。

如果你有这样的项目，欢迎先到[交流与协作](https://github.com/wanhenger/suanli-xiaxiang/issues/new?template=community.yml)说说：**你自己已经做了什么、缺的是什么资源、用到资源后想验证什么。** 不接代做作业、代考、代写，也不把这里当免费算力领取处。有没有资源、能帮到哪一步，要看实际需求和志愿者的时间。

---

这是自愿互助，不承诺接单或完成时间。Issue 是公开的，请只分享有权公开的内容，不要贴密钥、公司内部代码或私人数据。仓库自有文档和表单使用 [MIT 许可](LICENSE)，各外链项目遵循其原有许可。

