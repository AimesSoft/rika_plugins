# niconico 弹幕

让梨花给你在看的视频补上 niconico 的评论弹幕。把 niconico 的视频编号、链接或系列页给她，
她会列出视频，再把你要的那一个的公开评论存成 XML，交给 NipaPlay 导入。

NipaPlay 自带弹弹play 弹幕；这个技能用在你想要 niconico 评论，或者手上就是 niconico 视频的时候。

## 可以这样问梨花

- “把这个 niconico 视频的评论导进来：https://www.nicovideo.jp/watch/sm47097733”
- “这个系列（series/1000）一共有哪些视频？第 2 个的弹幕要一下。”

## 数据来源

- 视频信息：`https://www.nicovideo.jp/api/watch/v3_guest/<视频ID>`（匿名接口）
- 系列：`https://nvapi.nicovideo.jp/v2/series/<系列ID>`
- 评论：`https://public.nvcomment.nicovideo.jp/v1/threads`

都是公开接口，不登录、不使用 Cookie，不绕过会员、付费或地区限制。

## 限制

- 公开评论只是接口给出的一部分，不是全部历史评论；老视频只拿到很小一部分。
- 官方动画（so 开头）大多只限日本地区观看，日本以外会被拒绝，梨花会如实告诉你；本技能在日本以外只验证了用户投稿的视频和系列。
- 需要登录、付费的视频无法获取。
- 已有的同名文件不会被覆盖。

## 更新日志

### 1.0.0

- 首个版本：`episodes`（视频、series 系列）、`fetch`（取公开评论，转成 B 站格式 XML）。
