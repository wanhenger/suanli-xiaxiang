# 开源贡献记录

这是首批 **27 份公开 PR、涉及 26 个仓库** 的清单，不是我名下维护的仓库列表。同一个仓库可以有多份贡献。以各 PR 本身和维护者公开回复为准；本页是活动快照，不同步 GitHub 的实时状态。

**快照（2026 年 12月29日 20:54，北京时间）：9 份已合并，1 份手动采纳后原 PR 关闭，17 份开放。**

## 已确认合并的案例

| PR | 做了什么 |
| --- | --- |
| [yuanshuzi/xuanqian #1](https://github.com/yuanshuzi/xuanqian/pull/1) | 纠正「今晚九点」「下午两点」等中文时间解析，让 4 组双语示例结果一致。 |
| [Vort3x-k/agy-stickers #1](https://github.com/Vort3x-k/agy-stickers/pull/1) | 重新打包表情时保留元数据。维护者确认 Windows 构建产物逐字节一致，5 项 CI 全通过。 |
| [yxiong/xy_python_utils #3](https://github.com/yxiong/xy_python_utils/pull/3) | 让旋转与四元数函数支持直接传入 Python 列表。 |
| [wyatthoho/tw-securities-collector #11](https://github.com/wyatthoho/tw-securities-collector/pull/11) | 解析证券数据前检查 HTTP 响应状态。 |
| [willygroup/logo2pdf #30](https://github.com/willygroup/logo2pdf/pull/30) | 让不同尺寸、旋转页面混排的 PDF 上仍能看见水印；已合入 develop。 |
| [neonrust/epm #71](https://github.com/neonrust/epm/pull/71) | 让剧集时长在发布日期和预计日期等显示中一致。 |
| [k0va1/gemfather-cli #13](https://github.com/k0va1/gemfather-cli/pull/13) | 让帮助和版本参数直接返回，不会误进交互界面。 |

| [Dreamcraft-F/PathPilot #1](https://github.com/Dreamcraft-F/PathPilot/pull/1) | 防止后台清理误删刚收藏或重新访问的记录。 |
| [Dreamcraft-F/PathPilot #2](https://github.com/Dreamcraft-F/PathPilot/pull/2) | 修复使用指南里 7 个会跳回首页的目录链接。 |

## 已采纳，原 PR 未直接合并

- [hxfuxyy/iPadOS-nabu #14](https://github.com/hxfuxyy/iPadOS-nabu/pull/14)：维护者将 `pkg-config` 修复手动纳入 `27.2`（[f208a91](https://github.com/hxfuxyy/iPadOS-nabu/commit/f208a91)），保留作者署名；尚未确认完整容器构建通过。GitHub 上原 PR 是关闭，不是合并。

## 尚在开放中的 17 份 PR

以下只做索引，不把提交、CI 通过或维护者回复算成合并。点链接看最新状态。

- [hpolloni/rdsline #19](https://github.com/hpolloni/rdsline/pull/19)
- [bmccool/pyMcCool #55](https://github.com/bmccool/pyMcCool/pull/55)
- [mathiaspeters/raekna #19](https://github.com/mathiaspeters/raekna/pull/19)
- [mniak/bench #60](https://github.com/mniak/bench/pull/60)
- [valbeat/whatday #41](https://github.com/valbeat/whatday/pull/41)
- [seijinrosen/gtfu #248](https://github.com/seijinrosen/gtfu/pull/248)
- [ykominami/rsstsvop #150](https://github.com/ykominami/rsstsvop/pull/150)
- [mateuszstompor/kdtree #27](https://github.com/mateuszstompor/kdtree/pull/27)
- [ykominami/mdextab #150](https://github.com/ykominami/mdextab/pull/150)
- [mwennrich/echoserver #49](https://github.com/mwennrich/echoserver/pull/49)
- [napca/hakios-beryllium #1](https://github.com/napca/hakios-beryllium/pull/1)
- [iidamie/hakios-oneplus-ace6 #5](https://github.com/iidamie/hakios-oneplus-ace6/pull/5)
- [aravindkoneru/Walden #14](https://github.com/aravindkoneru/Walden/pull/14)
- [dusansimic/shanghai #7](https://github.com/dusansimic/shanghai/pull/7)
- [Nanoskopie/pySICM_Analysis #53](https://github.com/Nanoskopie/pySICM_Analysis/pull/53)
- [superKoder/picdedupe #9](https://github.com/superKoder/picdedupe/pull/9)
- [davidkonrad/Crudder #36](https://github.com/davidkonrad/Crudder/pull/36)

如果你在这次活动中提交了修复，欢迎在[交流与协作](https://github.com/wanhenger/suanli-xiaxiang/issues/new?template=community.yml)留言，带上原 Issue 和 PR 链接，方便核对。

## 后续贡献

- [OmniForge #12](https://github.com/asny374/OmniForge/pull/12) · **已提交，待审核**。修正底栏将排队任务显示为「执行中」的问题，并优先展示正在执行的任务。三个模拟用例通过，未做 Windows 真机验证。
- [BackupX #239](https://github.com/Awuqing/BackupX/pull/239) · **已提交，待审核**（关联 [#1](https://github.com/wanhenger/suanli-xiaxiang/issues/1)）。统一维护窗口校验为 Master 本地时区、修复绑定本机 Master 节点时差异备份退化为全量的问题，并使 CDC 仓库扫描对齐普通归档跳过目录内越界外部符号链接。macOS arm64 上 `make verify-server`、竞态测试与 `GOOS=windows GOARCH=amd64` 交叉编译通过；未做 Windows 真机、前端及容器验证。
