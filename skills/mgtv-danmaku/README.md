# 芒果TV 弹幕

让梨花给你在看的动漫补上芒果TV 的弹幕。把芒果TV 作品或单集的链接、编号给她，她会解析出各集
（集号、标题、时长，以及取弹幕要用的 vid），再把你要的那一集的公开弹幕存成 B 站格式的 XML，
交给 NipaPlay 导入到对应的那一集。

NipaPlay 自带弹弹play 弹幕；这个技能用在你想看芒果TV 弹幕，或者弹弹play 没有收录的时候。

## 可以这样问梨花

- “这一集用芒果TV 的弹幕：https://www.mgtv.com/b/906333/24731586.html”
- “把《幻音少女》第 1 到 3 集的芒果TV 弹幕导进来。”
- “芒果TV 上这部番更新到第几集了？”

## 数据来源

- 作品与各集：`https://pcweb.api.mgtv.com/episode/list`、`https://pcweb.api.mgtv.com/video/info`
- 弹幕：`https://galaxy.bz.mgtv.com/rdbarrage`（每分钟一段）；`https://galaxy.bz.mgtv.com/getctlbarrage`（只读 `barrage_count` 作为站点自报总数）

都是公开接口，不登录、不使用 Cookie，不绕过会员或地区限制。

### 参考过的开源项目

只参考接口思路，没有复制任何代码：

- [cxfksword/jellyfin-plugin-danmu](https://github.com/cxfksword/jellyfin-plugin-danmu)（GPL-3.0，仅参考接口思路）：`getctlbarrage` 与 `cdn/opbarrage`、CDN 分段 `<cdn_version>/<n>.json` 的用法。实测这些来源与 `rdbarrage` 返回完全相同的条目。
- [huangxd-/danmu_api](https://github.com/huangxd-/danmu_api)（AGPL-3.0，仅参考接口思路）。
- [lzq-hopego/get-danmu](https://github.com/lzq-hopego/get-danmu)（MIT，仅对照，未复制代码）。

## 限制

- 繁忙的分钟每段最多约 355 条（结果里的 `capped_minutes` 会列出触顶的分钟；芒果TV 自己的 CDN 分段是同一批），热门作品的弹幕是抽样；新番弹幕池本来就小，可能只有几条。
- 弹幕统一导出为白色滚动弹幕，颜色和顶部、底部样式拿不到。
- 部分作品在某些地区看不到，接口会报错；梨花会如实告诉你，而不是说“没有弹幕”。
- 有读取失败的分钟段会在结果里列出，此时 XML 不完整。
- 芒果TV 的集号可能和你的文件不一样，导入前她会先核对。已有的同名文件不会被覆盖。

## 更新日志

### 1.1.0

- `fetch` 新增 `capped_minutes`（触到每分钟上限的分钟）和 `site_reported_count`（站点自报总数）；核对了 CDN 分段与 `cdn/opbarrage`，与 `rdbarrage` 条目完全相同，故弹幕来源不变。

### 1.0.0

- 首个版本：`episodes`（作品或单集链接、cid、vid）、`fetch`（按单集或作品加集号取公开弹幕，转成 B 站格式 XML）。
