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

参考过的开源项目（只参考思路，没有复制代码）：

- [Ajatt-Tools/kitsunekko-tools](https://github.com/Ajatt-Tools/kitsunekko-tools)（AGPL-3.0，仅参考接口思路）：它用站点带 API 密钥的接口镜像整站，并按 `x-ratelimit-*` 与 429 限速。本技能不用需要密钥的接口，只读公开目录页；借鉴的是“遇到 429 要按等待时间退让”和字幕/压缩包的扩展名分类（srt、ass、ssa；zip、rar、7z）。
- [Ajatt-Tools/kitsunekko-mirror](https://github.com/Ajatt-Tools/kitsunekko-mirror)（仓库无许可声明，仅参考）：确认站点目录结构 `subtitles/japanese/<作品>/`。
- [HasanAbbadi/mpv-kitsunekko](https://github.com/HasanAbbadi/mpv-kitsunekko)（MIT，仅参考思路，没有使用其代码）。

## 限制

- 作品目录多是罗马字或英文名，用中文名常搜不到；没有集号与视频的对应，要靠文件名自己核对。
- 有的是单集 `.srt`/`.ass`，有的是整季的 `.zip`/`.rar`；脚本原样保存，不解压。
- 老文件的编码可能是 Shift-JIS 等，脚本不转换；`fetch` 会给出 `encoding_guess` 作为线索。
- 站点偶尔中途断开连接，脚本会重试两次；仍失败时如实报错，不等于“没有字幕”。
- 站点时间没有标明时区。

## 更新日志

### 1.1.0

- `fetch` 对文本字幕多给 `encoding_guess`（utf-8、utf-8-sig、utf-16、cp932、euc_jp 或 null），只是线索，文件仍原样保存。
- zip 里没有 UTF-8 标志的日文文件名按 CP932 还原，不再显示成乱码。
- 遇到 HTTP 429 时按 `Retry-After`（20 秒内）退让重试，否则如实报错。

### 1.0.0

- 首个版本：`search`（按名字或最近更新找作品）、`files`（列出作品目录的文件）、`fetch`（保存一个文件到新路径）。
