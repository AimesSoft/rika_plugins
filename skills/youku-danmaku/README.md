# 优酷弹幕

让梨花给你在看的优酷作品补上优酷的弹幕。把优酷的播放页链接、作品链接或编号给她，她会解析出各集
（集号、标题，以及取弹幕要用的 vid），再把你要的那一集的公开弹幕按分钟取下来，
存成 B 站格式的 XML，交给 NipaPlay 导入到对应的那一集。

NipaPlay 自带弹弹play 弹幕；这个技能用在你想看优酷弹幕，或者弹弹play 没有收录的时候。

## 可以这样问梨花

- “这一集用优酷的弹幕：https://v.youku.com/v_show/id_XNjUyMTEyMTg0MA==.html”
- “把《沧元图》第 104 到 106 集的优酷弹幕都导进来。”
- “优酷这部番更新到第几集了？”

## 数据来源

- 作品与分集目录：`https://acs.youku.com/h5/mtop.youku.columbus.gateway.new.execute/1.0/`（网页播放页自己用的接口，与弹幕共用匿名令牌，按集号区间分页）
- 弹幕：`https://acs.youku.com/h5/mopen.youku.danmu.list/1.0/`，按分钟请求；接口要求的匿名令牌 Cookie 由优酷发给每个访客，
  只保存在脚本进程的内存里，不写入磁盘

不登录，不读取你的 Cookie 或浏览器数据，不抓需要验证码的网页，不绕过会员或地区限制。

## 参考过的开源项目

- [huangxd-/danmu_api](https://github.com/huangxd-/danmu_api)（AGPL-3.0）：仅参考接口思路（分钟分段、`mopen.youku.danmu.list` 的签名与 pos 对应），未复制代码；它的分集目录用了第三方 openapi 应用 ID，本技能没有采用。
- [cluntop/tvbox](https://github.com/cluntop/tvbox)（MIT）：参考了 `mtop.youku.columbus.gateway.new.execute` 的调用方式和按 `itemStartStage` 翻页的做法，代码为自己重写，未复制。

## 限制

- 优酷每分钟只给一部分弹幕（热门时段是抽样），不是完整历史。
- 部分作品在某些地区看不到，接口会报错或返回空目录；梨花会如实告诉你，而不是说“没有弹幕”。
- 有分段失败时默认不写文件，不会把残缺的弹幕当成完整的。
- 目录不给每集的时长和发布时间；只有被请求的那一集（`requested_episode`、`fetch`）有时长。
- 优酷的集号可能和你的文件不一样，导入前她会先核对。
- 已有的同名文件不会被覆盖。
- 这类自动访问可能违反优酷的服务条款。

## 更新日志

### 1.1.0

- 分集目录改用播放页自己的 mtop 接口，不再依赖优酷开放平台的第三方应用 ID，也不再访问 openapi.youku.com；代价是目录里没有每集时长和发布时间（`fetch` 仍会查所取那一集的时长）。
- 弹幕颜色为数字字符串时也能识别。

### 1.0.0

- 首个版本：`episodes`（播放页链接、作品链接、vid、showid）、`fetch`（按 vid 或作品内集号取公开弹幕，输出 B 站格式 XML）。
