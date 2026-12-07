# Kitsunekko 日文字幕

让梨花在 [Kitsunekko](https://kitsunekko.net) 的日文字幕目录里找番剧的日语字幕。她按作品名
查目录，列出里面的字幕文件（文件名、大小、更新时间、链接），你要哪一个，她就存成一个新文件，
再按你的意思交给 NipaPlay 导入到对应的那一集。

常用在：想看日语字幕学日语，或手上是没有字幕的生肉。

## 可以这样问梨花

- “在 Kitsunekko 找找《Yani Neko》的日文字幕。”
- “这个目录里有哪些集的字幕？”
- “把第 3 集的日文字幕存下来，导入到这个视频。”

## 数据来源

- 作品目录：`https://kitsunekko.net/dirlist.php?dir=subtitles/japanese/`（可按更新时间排序）
- 某个作品的文件：`https://kitsunekko.net/dirlist.php?dir=subtitles/japanese/<作品>/`
- 文件本身：`https://kitsunekko.net/subtitles/japanese/…`

只读公开页面，不登录、不读取任何账号或 Cookie，所有请求逐个发出。

## 限制

- 作品目录多是罗马字或英文名，用中文名常搜不到；没有集号与视频的对应，要靠文件名自己核对。
- 有的是单集 `.srt`/`.ass`，有的是整季的 `.zip`/`.rar`；脚本原样保存，不解压。
- 老文件的编码可能是 Shift-JIS 等，脚本不转换。
- 站点偶尔中途断开连接，脚本会重试两次；仍失败时如实报错，不等于“没有字幕”。
- 站点时间没有标明时区。

## 更新日志

### 1.0.0

- 首个版本：`search`（按名字或最近更新找作品）、`files`（列出作品目录的文件）、`fetch`（保存一个文件到新路径）。
