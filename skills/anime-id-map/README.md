# 跨来源 ID 对照

让梨花在各个番剧数据库的编号之间对照。给她任何一个 ID（AniList、MyAnimeList、AniDB、Kitsu、TMDB、TVDB、IMDb），
她会去两份公开的社区映射表里查，把其他来源的 ID，以及 AniDB 到 TVDB/TMDB 的季与集偏移原始记录拿给你看。

两份表分别标明出处，不会被合并成一个结论：这些只是外部事实，哪个对应关系成立、偏移怎么用到你的文件上，
由梨花结合你的媒体库判断，有疑问会先问你。

## 可以这样问梨花

- “AniList 182255 在 TMDB 和 TVDB 上分别是哪个？”
- “《葬送的芙莉莲》第二季在 TVDB 上是第几季？集号要不要加偏移？”
- “这个 TVDB 系列对应哪几个 AniDB 条目？”

## 数据来源

- [Fribb/anime-lists](https://github.com/Fribb/anime-lists)：`anime-list-full.json`（约 7.5 MB）
- [Anime-Lists/anime-lists](https://github.com/Anime-Lists/anime-lists)：`anime-list.xml`（约 1.7 MB，AniDB↔TVDB，含季与集偏移）

两份都从 `raw.githubusercontent.com` 读取；缓存在梨花指定的文件夹或系统临时目录，默认 24 小时后更新。
不登录、不读取任何账号或 Cookie。过期后用 ETag 核对，没变就不重新下载；刷新失败时退回旧缓存并如实标注。

- 参考了 [Anime-Lists/anime-lists](https://github.com/Anime-Lists/anime-lists) 的 README（`anime-list.xml` 与 `anime-list-full.xml` 的差别、`tvdbid` 的特殊取值、`mapping` 写法），仓库页面没有标明许可证，只参考格式说明，没有复制代码。
- [Fribb/anime-lists](https://github.com/Fribb/anime-lists) 没有标明许可证，只读取它发布的数据，没有复制代码。

## 限制

- 社区维护的数据，可能缺漏、滞后或有误；查不到不等于对应关系不存在。
- 偏移记录原样给出，不做换算。
- 首次使用要下载约 9 MB。

## 更新日志

### 1.1.0

- 缓存过期后用 ETag 核对，没变化不重新下载；刷新失败时退回旧缓存并标注 `stale`；缓存文件损坏时自动重新下载一次。
- 新增 `--tmdb-type tv|movie`，区分编号相同的剧集与电影。

### 1.0.0

- 首个版本：`lookup`（七种 ID 查两份表的原始记录）、`cache-info`。
