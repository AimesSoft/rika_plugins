# AcFun 弹幕

让梨花给你在看的番剧补上 AcFun（A 站）的弹幕。把 AcFun 番剧或视频的链接、编号给她，她会解析出各集
（集号、标题，以及取弹幕要用的 videoId），再把你要的那一集的公开弹幕存成 B 站格式的 XML，
交给 NipaPlay 导入到对应的那一集。

NipaPlay 自带弹弹play 弹幕；这个技能用在你想看 AcFun 弹幕，或者弹弹play 没有收录的时候。

## 可以这样问梨花

- “这一集用 AcFun 的弹幕：https://www.acfun.cn/bangumi/aa6145679_0_2171359”
- “把 AcFun 上这部番第 1 到 3 集的弹幕都导进来。”
- “这部番在 A 站更新到第几集了？”

## 数据来源

- 番剧、视频页面：`https://www.acfun.cn/bangumi/aa<番剧id>`、`https://www.acfun.cn/v/ac<视频id>`（读取页面内嵌的作品和分集数据）
- 弹幕：`https://www.acfun.cn/rest/pc-direct/new-danmaku/poll`
- 弹幕接口需要 AcFun 发给每个访客的匿名 `_did` Cookie，只在本次运行的内存里使用

不登录，不读取你的任何 Cookie，不绕过会员或地区限制。

2026-12 对照了另外两个公开接口：分页的 `new-danmaku/list`（`resourceId`、`pcursor`、`count`）和按 30 秒窗口取的
`new-danmaku/pollByPosition`。在三个视频上三者返回的弹幕集合完全一致（例如 ac4741185 都是 577 条，
站点自称 2308 条；番剧 aa6145679 第 1 集都是 215 条，自称 318 条），所以保留单次 `poll`。
站点自称的总数多出的部分，匿名公开接口都不给。

参考过的开源项目（只参考接口用法，没有复制任何代码）：

- [dolacmeo/acfunsdk](https://github.com/dolacmeo/acfunsdk)，MIT：`new-danmaku/list` 的参数与分页方式
- [lifegpc/bili](https://github.com/lifegpc/bili)，AGPL-3.0：仅参考接口思路（`list` 的 `pcursor` 分页）
- [succlz123/AcFun-Client-Multiplatform](https://github.com/succlz123/AcFun-Client-Multiplatform)，未声明许可证：仅参考接口思路（`pollByPosition` 的窗口参数）
- [tiansh/ass-danmaku](https://github.com/tiansh/ass-danmaku)，MPL-2.0：仅参考接口思路（`poll` 的用法）

## 限制

- 公开接口给出的弹幕可能少于站点显示的总数，不是全部历史弹幕；两个数字都会如实报告。
- 不取特效（高级）弹幕；颜色、顶部和底部样式保留。
- 部分作品在某些地区看不到，接口会报错；梨花会如实告诉你，而不是说“没有弹幕”。
- AcFun 的集号可能和你的文件不一样，导入前她会先核对。已有的同名文件不会被覆盖。

## 更新日志

### 1.0.0

- 首个版本：`episodes`（番剧 aa 编号或链接、视频 ac 编号或链接、分 P）、`fetch`（按单集或作品加集号取公开弹幕，转成 B 站格式 XML）。
