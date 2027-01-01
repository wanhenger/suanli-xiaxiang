# Enryu-A

[GitHub · Enryu-A](https://github.com/Enryu-A) · [志愿者荣誉墙](../志愿者荣誉墙.md) · [贡献汇总](../贡献成果汇总.md#通过其他方式交付的贡献)

## 从测试文件里找出容易重复的提醒

在 [BackupX 求助 #1](https://github.com/wanhenger/suanli-xiaxiang/issues/1#issuecomment-8211466754) 中，Enryu-A 用虚构任务检查了跨年时区换算和导出日期范围。连续导出同一批任务，时间相同，事件 UID 却变了。再次导入时，有些日历可能会保留两份提醒。

应项目作者建议，Enryu-A 把复测结果和更新旧日历的提示文案提交到 [BackupX #243](https://github.com/Awuqing/BackupX/issues/243)。这次核对了导出的 ICS 文件，具体日历客户端的去重行为尚未实测。

## 给知知的选题排名做一次敏感性检查

[求助 #12 中的复算代码和建议](https://github.com/wanhenger/suanli-xiaxiang/issues/12#issuecomment-8215958404)用两组模拟分数测试五个维度的权重。每次把 10 个百分点从一项挪给另一项，20 种调整中有 4 种会翻转排名。维护者可以优先复核最容易改变结果的评分依据。

## 复现与技术反馈

纽约夏令时结束当天，相隔一小时的两个时刻，登机牌上都写着 01:30。Enryu-A [给出可复现的时间对照](https://github.com/roznet/flyfunboarding/issues/4#issuecomment-8216456075)，维护者[加入时区标记并上线](https://github.com/roznet/flyfunboarding/issues/4#issuecomment-8232069847)后，他又[复测了重复时段和普通时段](https://github.com/roznet/flyfunboarding/issues/4#issuecomment-8240607565)。

[登记 #37](https://github.com/wanhenger/suanli-xiaxiang/issues/37) 与[补登记 #38](https://github.com/wanhenger/suanli-xiaxiang/issues/38)中的测试、代码审查和补丁按公开交付记录逐项核对。[查看其他贡献明细](../贡献成果汇总.md#enryu-feedback)。上方两个求助中的交付只登记一次，其他贡献与 PR 采纳数分别统计。

<!-- registration:start -->
## 自动收录的登记

[登记帖 #37](https://github.com/wanhenger/suanli-xiaxiang/issues/37) · [登记帖 #38](https://github.com/wanhenger/suanli-xiaxiang/issues/38) · [登记帖 #41](https://github.com/wanhenger/suanli-xiaxiang/issues/41)

| 上游 PR | 进度 |
| --- | --- |
| [asny374/OmniForge #18](https://github.com/asny374/OmniForge/pull/18) | 已合并 |
| [asny374/TWS-Air3Pro-Compose #3](https://github.com/asny374/TWS-Air3Pro-Compose/pull/3) | 已合并 |
| [astropy/sphinx-astropy #111](https://github.com/astropy/sphinx-astropy/pull/111) | 关闭未采纳 |
| [causegraph/cg-data-scripts #9](https://github.com/causegraph/cg-data-scripts/pull/9) | 开放 |
| [cemsbv/py-pilecore #306](https://github.com/cemsbv/py-pilecore/pull/306) | 开放 |
| [chime-experiment/dias #220](https://github.com/chime-experiment/dias/pull/220) | 开放 |
| [christoph-teichmeister/yamsa #567](https://github.com/christoph-teichmeister/yamsa/pull/567) | 关闭未采纳 |
| [cjcodeproj/medialibrary #296](https://github.com/cjcodeproj/medialibrary/pull/296) | 开放 |
| [CoreC-Dev/CoreC #34](https://github.com/CoreC-Dev/CoreC/pull/34) | 已合并 |
| [CoreC-Dev/CoreC-Dashboard #35](https://github.com/CoreC-Dev/CoreC-Dashboard/pull/35) | 已合并 |
| [ddrscott/golumn #29](https://github.com/ddrscott/golumn/pull/29) | 开放 |
| [dkren821/thermoelectric-workbench #4](https://github.com/dkren821/thermoelectric-workbench/pull/4) | 开放 |
| [effekt-lang/effekt-vscode #210](https://github.com/effekt-lang/effekt-vscode/pull/210) | 已合并 |
| [elimu-ai/model #431](https://github.com/elimu-ai/model/pull/431) | 已合并 |
| [FalveyLibraryTechnology/VuDL #458](https://github.com/FalveyLibraryTechnology/VuDL/pull/458) | 开放 |
| [Galaco/keyvalues #14](https://github.com/Galaco/keyvalues/pull/14) | 开放 |
| [GEWIS/parelpracht #245](https://github.com/GEWIS/parelpracht/pull/245) | 开放 |
| [HomeroKemmerich/journalistic-importer #7](https://github.com/HomeroKemmerich/journalistic-importer/pull/7) | 开放 |
| [ingeniumdesign/indexed_search_autocomplete #42](https://github.com/ingeniumdesign/indexed_search_autocomplete/pull/42) | 开放 |
| [isosuite/releso #86](https://github.com/isosuite/releso/pull/86) | 开放 |
| [Jacob-Stevens-Haas/mitosis #68](https://github.com/Jacob-Stevens-Haas/mitosis/pull/68) | 开放 |
| [Jay1023CN/QuotaGlass #45](https://github.com/Jay1023CN/QuotaGlass/pull/45) | 已合并 |
| [JohT/data-restructor-js #575](https://github.com/JohT/data-restructor-js/pull/575) | 开放 |
| [kit-data-manager/ro-crate-java #403](https://github.com/kit-data-manager/ro-crate-java/pull/403) | 开放 |
| [kkloas/astrbot_plugin_name_fight #6](https://github.com/kkloas/astrbot_plugin_name_fight/pull/6) | 已合并 · [求助 #31](https://github.com/wanhenger/suanli-xiaxiang/issues/31#issuecomment-8247269513) |
| [kore/portalific #17](https://github.com/kore/portalific/pull/17) | 开放 |
| [li20240713/EQReply #9](https://github.com/li20240713/EQReply/pull/9) | 已合并 |
| [mateusabelli/http-language-server #51](https://github.com/mateusabelli/http-language-server/pull/51) | 开放 |
| [mdolab/baseclasses #108](https://github.com/mdolab/baseclasses/pull/108) | 关闭未采纳 |
| [metcoder95/cloud-pine #107](https://github.com/metcoder95/cloud-pine/pull/107) | 开放 |
| [nfischer/rainbows-lang #67](https://github.com/nfischer/rainbows-lang/pull/67) | 已合并 |
| [noir-lang/vscode-noir #126](https://github.com/noir-lang/vscode-noir/pull/126) | 开放 |
| [OpenJobDescription/openjd-adaptor-runtime-for-python #294](https://github.com/OpenJobDescription/openjd-adaptor-runtime-for-python/pull/294) | 开放 |
| [ot4i/ace-maven-plugin #22](https://github.com/ot4i/ace-maven-plugin/pull/22) | 开放 |
| [reswitched/robocop-ng #99](https://github.com/reswitched/robocop-ng/pull/99) | 开放 |
| [retrixe/ecthelion #71](https://github.com/retrixe/ecthelion/pull/71) | 开放 |
| [sigmagamma/portl #101](https://github.com/sigmagamma/portl/pull/101) | 开放 |
| [Smithed-MC/UX #104](https://github.com/Smithed-MC/UX/pull/104) | 开放 |
| [SpaceXLand/client #432](https://github.com/SpaceXLand/client/pull/432) | 开放 |
| [StefanSchubert/aquarium_IoT #10](https://github.com/StefanSchubert/aquarium_IoT/pull/10) | 已合并 |
| [supcik/zipserve #3](https://github.com/supcik/zipserve/pull/3) | 开放 |
| [Sven65/TagBot #34](https://github.com/Sven65/TagBot/pull/34) | 开放 |
| [synyx/tuwat #331](https://github.com/synyx/tuwat/pull/331) | 开放 |
| [The4thLaw/demyo #363](https://github.com/The4thLaw/demyo/pull/363) | 开放 |
| [toolsforexperiments/labcore #122](https://github.com/toolsforexperiments/labcore/pull/122) | 开放 |
| [ucphhpc/migrid-sync #800](https://github.com/ucphhpc/migrid-sync/pull/800) | 开放 |
| [vil02/adv_2023 #631](https://github.com/vil02/adv_2023/pull/631) | 已合并 |
| [vil02/string_to_code_proj #903](https://github.com/vil02/string_to_code_proj/pull/903) | 开放 |
| [zmagyar/extjs-loader #21](https://github.com/zmagyar/extjs-loader/pull/21) | 已合并 |
<!-- registration:end -->
