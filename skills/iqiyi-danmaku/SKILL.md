---
name: iqiyi-danmaku
description: 用户想要爱奇艺（iqiyi.com）动漫、国创等作品的弹幕时使用；按标题搜作品，或把 a_/v_ 链接、albumId、tvid 解析成各集（含 tvid、时长），再把某一集的公开弹幕（分段取全）转成 B 站格式 XML 存成新文件，之后交给 danmaku.import。
---

# 爱奇艺弹幕

只用爱奇艺公开接口，不登录、不带 Cookie。`<skill>` 是本技能文件夹的绝对路径；
Windows 用 `python` 代替 `python3`。输出 UTF-8 JSON；出错时 stderr 是 `{"error": ...}`，退出码非零。

弹幕首选已有的弹弹play 剧集身份；用户要爱奇艺弹幕、或弹弹play 没有时再用本技能。

## 命令

目标（TARGET）可以是 `https://www.iqiyi.com/a_….html`（作品）、`…/v_….html`（某一集）、albumId 或 tvid 数字
（也可写成 `aid123…`、`tvid123…`）。国际站 iq.com 不支持。

| 命令 | 作用 |
| --- | --- |
| `python3 <skill>/iqiyi_danmaku.py search 标题 [--limit 10]` | 在爱奇艺站内按标题找作品（只列爱奇艺自己的作品，不含它转载的腾讯、优酷等） |
| `python3 <skill>/iqiyi_danmaku.py episodes TARGET [--limit 60] [--offset 0]` | 作品信息和各集 |
| `python3 <skill>/iqiyi_danmaku.py fetch v_链接或tvid --out 文件.xml` | 这一集的弹幕写成 B 站格式 XML |
| `python3 <skill>/iqiyi_danmaku.py fetch a_链接或albumId --episode 3 --out 文件.xml` | 作品里集号（`index`）为 3 的那集 |

`fetch` 可加 `--include-replies` 保留回复类评论（默认不要）。`--out` 必须是不存在的新文件，所在文件夹必须已存在；
已有文件绝不覆盖。XML 放在 harness 的 `records/` 等输出目录，不要写进视频所在的共享目录。

## 输出

`search`：`albums[]`（`title`、`album_id`、`url`、`channel`、`region`、`release_date`、`total_episodes`、`badge`），`total_results`、`truncated`。

`episodes`：

- `platform`（`iqiyi`）；`album`：`album_id`、`title`、`url`、`channel_id`、`total_declared`、`latest_order`、`period`（首播日期）。
- `episodes[]`：`index`（集号）、`title`、`subtitle`、`tvid`、`platformVideoId`（即 tvid 的字符串）、`duration_seconds`、`published`、`badge`（会员/付费）、`url`。
- 用 v_ 链接或 tvid 查询时另有 `requested_episode`；`total_episodes`、`offset`、`returned`、`truncated`；`warnings`
  （例如爱奇艺宣称最新到第 102 集但列表只有 100 条）。

`fetch`：`path`（写好的文件绝对路径）、`format`（`bilibili_xml`）、`platform`、`platformVideoId`（tvid）、`comments`（条数）、
`replies_skipped`、`segments`（成功的段数）、`segments_expected`、`segments_failed`（失败的段号和原因）、`bytes`、`episode`、`xml_note`；
有失败的段时有 `warning`，0 条时也有 `warning`。

## 限制

- 弹幕按每 5 分钟一段取全；只有成功的段才计入。`segments_failed` 非空表示 XML 不完整，要如实告诉用户。
- 爱奇艺把一整集都没有弹幕（或不开放）的情况表现为 HTTP 404，此时不写文件、报错退出；这不等于“接口坏了”，也不能当作成功。
  刚上线的新番、会员抢先集、短片常见。
- 爱奇艺的时间只到整秒，同一秒的弹幕共用一个时间点；颜色保留，位置转成滚动、顶部、底部三种。用户信息只保留哈希。
- 部分作品在你所在的地区可能看不到；会员集的弹幕是否可读以 `fetch` 结果为准。
- 集号以爱奇艺为准，可能与本地文件、弹弹play 或 TMDB 的集数不同（年番连续编号、总集篇、花絮）。
- 多集时逐集串行获取，不要并发轰炸；被限流（HTTP 403/412/429）时停下来稍后再试。

## 接下来

- 先确认作品、季和集与本地文件的对应，再导入；有歧义时保留候选并询问用户。
- 导入：先 `./nipa describe danmaku.import` 看实时参数，再把 `path` 交给 `danmaku.import`，`platform` 填 `iqiyi`，
  `platformVideoId` 填 `fetch` 输出的 `platformVideoId`（tvid）；导入后回读 `danmaku` 状态核对。
- 只在用户要求时准备弹幕；这一步不下载视频，也不建立订阅。
