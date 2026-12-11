# 爱奇艺弹幕

让梨花给你在看的爱奇艺作品补上弹幕。把作品名、爱奇艺的作品或视频链接、或编号给她，她会解析出各集
（集号、标题、时长，以及取弹幕要用的 tvid），再把你要的那一集的公开弹幕取全，转成 B 站格式的 XML，
交给 NipaPlay 导入到对应的那一集。

NipaPlay 自带弹弹play 弹幕；这个技能用在你想看爱奇艺弹幕，或者弹弹play 没有收录的时候。

## 可以这样问梨花

- “这一集用爱奇艺的弹幕：https://www.iqiyi.com/v_105jzk16z6s.html”
- “把爱奇艺上《逆天邪神》第 60 到 62 集的弹幕都导进来。”
- “爱奇艺有没有《大主宰》？一共几集？”

## 数据来源

- 作品搜索：`https://search.video.iqiyi.com/o`
- 各集与作品信息：`https://pcw-api.iqiyi.com/albums/album/avlistinfo`、`/video/video/baseinfo/<tvid>`
- v_ / a_ 链接里的编号：`https://pcw-api.iq.com/api/decode/<编号>`（把页面编号换成 tvid / albumId，不读取网页）
- 弹幕：`https://cmts.iqiyi.com/bullet/…/<tvid>_300_<n>.z`（每 5 分钟一段）

都是公开接口，不登录、不使用 Cookie，不绕过会员或地区限制。

参考过的开源项目：

- [huangxd-/danmu_api](https://github.com/huangxd-/danmu_api)（AGPL-3.0）：仅参考接口思路（a_/v_ 编号的解码接口、弹幕分段的路径规则），没有复制代码。它用的新式 60 秒 `.br`（Brotli）分段需要标准库没有的解压器，所以本技能仍用 5 分钟 `.z` 分段。

## 限制

- 只取爱奇艺现在提供的公开弹幕；时间只到整秒，回复类评论默认不收。
- 没有弹幕或未开放的集，爱奇艺返回 404，技能不会写出文件，而是如实告诉你。
- 取不全（有段失败）时会列出失败的段，不会说成完整。
- 部分作品在某些地区看不到；不支持国际站 iq.com。
- 爱奇艺的集号可能和你的文件不一样，导入前她会先核对。
- 这类抓取可能违反爱奇艺的服务条款。已有的同名文件不会被覆盖。

## 更新日志

### 1.1.0

- 去掉 iPhone 样式的 User-Agent：a_/v_ 链接改用公开解码接口换出 tvid / albumId，不再读取 m.iqiyi.com 页面，现在只发写明来源的 `NipaPlay-Rika-Skill` UA。

### 1.0.0

- 首个版本：`search`（站内搜作品）、`episodes`（a_/v_ 链接、albumId、tvid）、`fetch`（分段取全公开弹幕并转成 B 站格式 XML）。
