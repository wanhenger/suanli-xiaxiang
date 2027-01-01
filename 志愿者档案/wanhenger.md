# 小白龙 Mars

[GitHub · wanhenger](https://github.com/wanhenger) · [志愿者荣誉墙](../志愿者荣誉墙.md) · [全体贡献](../贡献成果汇总.md)

<!-- totals:start -->
> [最新进度](../贡献成果汇总.md#prs-wanhenger) · 51 份上游 PR · 17 份已合并 · 1 份手动采纳 · 33 份开放
<!-- totals:end -->

以下手写记录保留登记时的进度和验证条件。

算力下乡发起人。喜欢给那些还在认真更新、却很少有人看见的小项目搭把手。

## iOS 与 Android 移植互助 · 2026 年 12 月 31 日

本轮在电脑上复现问题，用合成数据和模拟输入验证修复。各项目的回归测试都在 Python 3.9 和 3.12 下通过，未做真机启动或硬件验收。合并状态见[最新汇总](../贡献成果汇总.md#prs-wanhenger)。

| 上游 PR | 解决的问题与验证记录 |
| --- | --- |
| [hakancelikdev/ios-to-android-port #1](https://github.com/hakancelikdev/ios-to-android-port/pull/1) | iOS 文案导入 Android 时保留带 BOM 的 UTF-8 文件首条翻译，支持有字节序标记的 UTF-16。另用双语样例核对生成的 XML 和占位符。 |
| [ihavegoodnameiscool/iphone7-camera-bringup #2](https://github.com/ihavegoodnameiscool/iphone7-camera-bringup/pull/2) | 修复 iPhone 7 上 Android 相机日志解析越界，避免把下一条命令头读成缓冲池描述符。验证 63 和 64 条边界及截断输入。 |
| [aminnurrashid30987/iDroid-Android17 #1](https://github.com/aminnurrashid30987/iDroid-Android17/pull/1) | 为 iDroid 的 IPA 打包增加临时文件和输入路径检查。用测试 ZIP 验证失败时保留上次构建和两个原始输入。 |
| [ArThirtyFour/hakios-devices-lynx #3](https://github.com/ArThirtyFour/hakios-devices-lynx/pull/3) | Pixel 7a 的扬声器诊断改为按声道、按每次上电检查 PLL 锁定。前一次成功不再掩盖下一次缺失的记录。 |
| [Yu-DaTouX/hakios-thor #1](https://github.com/Yu-DaTouX/hakios-thor/pull/1) | 小米 12S Ultra 的连续手势统计去除重叠窗口重复计入的慢帧。样例中超过 18 毫秒的比例由误算的 50% 修正为 33%。 |
| [nokichh/hakios-shennong #1](https://github.com/nokichh/hakios-shennong/pull/1) | 修复小米 14 Pro 的 GPU 报表重复统计带宽和混入预热数据的问题。验证分组切换与低负载过滤。 |
| [lizi600jin/hakios-xaga #3](https://github.com/lizi600jin/hakios-xaga/pull/3) | 按实际的 4096 字节头块读取天玑 8100 的触摸日志，恢复末尾报告。覆盖短记录、长记录与正文截断。 |
| [zkken-y/mix2s-ios16.5 #1](https://github.com/zkken-y/mix2s-ios16.5/pull/1) | 修复小米 MIX 2S 在 Python 优化模式下构建时跳过闹钟和计时器校验的问题。用模拟配置验证校验失败时保留已有文件。 |
| [DoomGuy41/HAKIOS-Pixel8 #2](https://github.com/DoomGuy41/HAKIOS-Pixel8/pull/2) | 修复 Pixel 8 的 USB 日志工具把本地写入失败误报为手机断连的问题。模拟断流、连接重置和写入失败，验证重连与报错行为。 |
| [Yousef13710/IOS-for-Merlinx #5](https://github.com/Yousef13710/IOS-for-Merlinx/pull/5) | 修复 Redmi Note 9 录屏导出时同一毫秒内的多帧互相覆盖和时间戳偏差。用模拟编码器验证环形记录顺序、毫秒边界、旧格式和空记录。 |

---

截至 2026 年 12 月 30 日（北京时间），向 34 个上游仓库提交 35 份 PR。其中 10 份已合并，1 份手动采纳，24 份开放。另为 1 个项目交付成片评审。

## 已合并 · 10 份

| 上游 PR | 解决的问题与验证记录 |
| --- | --- |
| [asny374/OmniForge #12](https://github.com/asny374/OmniForge/pull/12) | 修正底栏任务状态，区分排队与执行，优先显示正在执行的任务。三个模拟场景通过，未做 Windows 真机验证。 |
| [Dreamcraft-F/PathPilot #2](https://github.com/Dreamcraft-F/PathPilot/pull/2) | 修复使用指南里 7 个会跳回首页的目录链接。 |
| [Dreamcraft-F/PathPilot #1](https://github.com/Dreamcraft-F/PathPilot/pull/1) | 清理失效路径时保留刚收藏或重新访问的路径。核心及补充测试 14 项通过，另做 100 轮交错验证，未做 Windows 真机验证。 |
| [yuanshuzi/xuanqian #1](https://github.com/yuanshuzi/xuanqian/pull/1) | 修正中文「今晚九点」「下午两点」等时间解析，让 4 组双语示例得到一致的卦盘。 |
| [Vort3x-k/agy-stickers #1](https://github.com/Vort3x-k/agy-stickers/pull/1) | 修好重新打包贴纸时丢失元数据的问题。维护者在 Windows 复核构建产物逐字节一致，5 项 CI 通过。 |
| [neonrust/epm #71](https://github.com/neonrust/epm/pull/71) | 让不同播出日期和倒计时旁的剧集时长保持一致。 |
| [k0va1/gemfather-cli #13](https://github.com/k0va1/gemfather-cli/pull/13) | 让帮助和版本参数直接返回，避免误入交互界面。 |
| [willygroup/logo2pdf #30](https://github.com/willygroup/logo2pdf/pull/30) | 修复不同尺寸、旋转页面混排时水印消失的问题。六种版式渲染复核，已合入 `develop`。 |
| [yxiong/xy_python_utils #3](https://github.com/yxiong/xy_python_utils/pull/3) | 让旋转和四元数函数支持直接传入 Python 列表。 |
| [wyatthoho/tw-securities-collector #11](https://github.com/wyatthoho/tw-securities-collector/pull/11) | 解析证券数据和请求日线前先检查 HTTP 响应状态。 |

## 手动采纳 · 1 份

| 上游 PR | 解决的问题与验证记录 |
| --- | --- |
| [hxfuxyy/iPadOS-nabu #14](https://github.com/hxfuxyy/iPadOS-nabu/pull/14) | 为 Ubuntu 镜像补上 Unicorn 需要的 pkg-config。维护者手动纳入 27.2，未确认完整容器构建。 [维护者确认](https://github.com/hxfuxyy/iPadOS-nabu/pull/14#issuecomment-8184776784) · [f208a91](https://github.com/hxfuxyy/iPadOS-nabu/commit/f208a916d3e0822686bbacaed0c77f5873825d6f) <!-- manual-adoption --> |

## 开放 · 24 份

| 上游 PR | 解决的问题与验证记录 |
| --- | --- |
| [lanyueliang12/k30pro-ios-por #1](https://github.com/lanyueliang12/k30pro-ios-por/pull/1) | 红米 K30 Pro 的 GPU 卡死分析工具遇到截断或缺行的串口日志时，保留已读出的统计信息，跳过不可靠的绘图匹配。Python 3.9 和 3.12 各 7 项模拟日志测试通过，未实机复测。 |
| [Luminous418/hakios-a32 #1](https://github.com/Luminous418/hakios-a32/pull/1) | 三星 Galaxy A32 的离线打包工具现在会指出输入缺失的区段并保留旧输出。用合成数据分别截短 5 个区段，均能拦截。4 组完整输入生成的文件与原版逐字节一致。Python 3.9 和 3.12 各 5 项测试通过，未刷机。 |
| [kiwiiiii-eth/hakios-fajita #9](https://github.com/kiwiiiii-eth/hakios-fajita/pull/9) | 一加 6T 的麦克风日志转换工具按次分开采集记录，缺行按原位置补静音，避免混入上次的采样。Python 3.9 和 3.12 各 8 项测试通过。另核对 48 组模拟日志及 16 个完整样本输出，未使用真实录音或手机。 |
| [Aisamo-fi/iDroidik #2](https://github.com/Aisamo-fi/iDroidik/pull/2) | 修复安卓镜像合并时混入校验清单或旧分片的问题。12 字节样本原来拼成 168 字节，修复后逐字节一致。macOS Bash 3.2 两种语言环境均通过测试，分片缺失或损坏时保留原输出。未刷机。 |
| [skiptools/skip-foundation #157](https://github.com/skiptools/skip-foundation/pull/157) | 修复[跨月天数计算错误 #104](https://github.com/skiptools/skip-foundation/issues/104)。构建通过后，在 JVM 上单独对比转译后的天数计算与苹果 Foundation，6 个时区共 7,308 组输入，差异从 3,928 组降至 0 组。本机缺少 Xcode 资源工具，未跑完整测试套件或安卓模拟器。[上游检查](https://github.com/skiptools/skip-foundation/actions/runs/52667595396)的安卓任务通过，macOS 任务因未分配到运行环境而取消，整次检查未通过。 |
| [0xBEEBAD/hakios-mt6768 #1](https://github.com/0xBEEBAD/hakios-mt6768/pull/1) | 修复截屏日志末帧残缺时读不到上一张完整画面的问题。用模拟日志覆盖缺行、截断和错误编码等情况，Python 3.9 和 3.12 各 4 项测试通过。未做真机验证。 |
| [Awuqing/BackupX #238](https://github.com/Awuqing/BackupX/pull/238) | 修复带尾斜杠的目录排除规则，避免升级后差异恢复误删排除项。双源 2,000 个样本中，预期保留的 1,000 个全部恢复。[求助与实测反馈](https://github.com/wanhenger/suanli-xiaxiang/issues/1#issuecomment-8206527692) |
| [napca/hakios-beryllium #1](https://github.com/napca/hakios-beryllium/pull/1) | 用上游锁定清单核对离线导出是否完整。21 项测试通过，未做真机或内核构建验证。 |
| [iidamie/hakios-oneplus-ace6 #5](https://github.com/iidamie/hakios-oneplus-ace6/pull/5) | 比较一加 Ace 6 的画布尺寸和触控坐标映射。7 项宿主机测试通过，尚未真机验证。 |
| [valbeat/whatday #41](https://github.com/valbeat/whatday/pull/41) | 让列表和随机查询支持指定日期。 |
| [seijinrosen/gtfu #248](https://github.com/seijinrosen/gtfu/pull/248) | 新增安静和详细输出选项。 |
| [aravindkoneru/Walden #14](https://github.com/aravindkoneru/Walden/pull/14) | 补充日志命令说明，重新加载已保存的日志路径。 |
| [hpolloni/rdsline #19](https://github.com/hpolloni/rdsline/pull/19) | 补测多行 SQL、报错恢复和继续查询。Python 3.8 至 3.12 本地各通过 36 项测试。 |
| [ykominami/rsstsvop #150](https://github.com/ykominami/rsstsvop/pull/150) | 修复读取无换行符末行时丢失内容的问题，补充 RSpec 测试。 |
| [mateuszstompor/kdtree #27](https://github.com/mateuszstompor/kdtree/pull/27) | 为 Kd::Tree 增加遍历能力并保留重复值。 |
| [dusansimic/shanghai #7](https://github.com/dusansimic/shanghai/pull/7) | 让未知构建目标返回明确错误。 |
| [bmccool/pyMcCool #55](https://github.com/bmccool/pyMcCool/pull/55) | 修复日志换行被输出成反斜杠文本的问题。六个 Python 版本各通过 53 项测试，排除 4 项外部服务测试。 |
| [mathiaspeters/raekna #19](https://github.com/mathiaspeters/raekna/pull/19) | 非法科学计数法输入时提示错误，避免保留上一次计算结果。 |
| [Nanoskopie/pySICM_Analysis #53](https://github.com/Nanoskopie/pySICM_Analysis/pull/53) | 重命名文件时保留当前选中的视图。 |
| [superKoder/picdedupe #9](https://github.com/superKoder/picdedupe/pull/9) | 元数据不足时跳过有歧义的图片匹配，减少误判。 |
| [davidkonrad/Crudder #36](https://github.com/davidkonrad/Crudder/pull/36) | 修复关联查询中 USING 列丢失的问题。 |
| [ykominami/mdextab #150](https://github.com/ykominami/mdextab/pull/150) | 修复紧凑表格单元格渲染并补充 RSpec 测试。 |
| [mwennrich/echoserver #49](https://github.com/mwennrich/echoserver/pull/49) | 仅对流式响应执行刷新操作，并传递刷新错误。 |
| [mniak/bench #60](https://github.com/mniak/bench/pull/60) | 支持为每个测试程序设置独立的超时时间。 |

## 成片评审 · 1 份

响应[《知知》第一集求助 #9](https://github.com/wanhenger/suanli-xiaxiang/issues/9)，对照[作者提供的成片](https://github.com/m668689/zhizhi/tree/12e70ea0ddcd5fc766b28cf87529bec471a881f4)核对画面、旁白和字幕，定位两处原文高亮错位或遮挡。[已交付带时间码的修改建议、120 秒 16 镜试剪方案和周更流程建议](https://github.com/wanhenger/suanli-xiaxiang/issues/9#issuecomment-8209099409)。未重剪或发布成片，不计入 PR 数。

---

[登记你的贡献](https://github.com/wanhenger/suanli-xiaxiang/issues/new?template=contribution.yml) · [复制个人页模板](个人档案模板.md) · [返回首页](../README.md)

<!-- registration:start -->
## 自动收录的登记

[登记帖 #27](https://github.com/wanhenger/suanli-xiaxiang/issues/27)

| 上游 PR | 进度 |
| --- | --- |
| [Awuqing/BackupX #244](https://github.com/Awuqing/BackupX/pull/244) | 开放 · [求助 #1](https://github.com/wanhenger/suanli-xiaxiang/issues/1#issuecomment-8241664371) |
| [Jay1023CN/QuotaGlass #51](https://github.com/Jay1023CN/QuotaGlass/pull/51) | 已合并 · [求助 #24](https://github.com/wanhenger/suanli-xiaxiang/issues/24#issuecomment-8226231488) |
| [li20240713/EQReply #28](https://github.com/li20240713/EQReply/pull/28) | 已合并 · [求助 #8](https://github.com/wanhenger/suanli-xiaxiang/issues/8#issuecomment-8241735700) |
| [m668689/zhizhi #3](https://github.com/m668689/zhizhi/pull/3) | 已合并 · [求助 #9](https://github.com/wanhenger/suanli-xiaxiang/issues/9#issuecomment-8241781895) |
| [m668689/zhizhi #4](https://github.com/m668689/zhizhi/pull/4) | 已合并 · [求助 #12](https://github.com/wanhenger/suanli-xiaxiang/issues/12#issuecomment-8241817887) |
| [m668689/zhizhi #5](https://github.com/m668689/zhizhi/pull/5) | 已合并 · [求助 #17](https://github.com/wanhenger/suanli-xiaxiang/issues/17#issuecomment-8241850934) |
<!-- registration:end -->
