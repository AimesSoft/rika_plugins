---
name: youku-danmaku
description: 用户想要优酷（youku）视频、动漫、国漫的弹幕时使用；把优酷播放页链接、作品页链接、vid 或 showid 解析成各集（含 vid），再把某一集的公开弹幕按分钟取全，转成 B 站格式 XML 存成新文件，之后交给 danmaku.import。
---

# 优酷弹幕

只用优酷公开接口，不登录、不读用户的 Cookie。`<skill>` 是本技能文件夹的绝对路径；
Windows 用 `python` 代替 `python3`。输出 UTF-8 JSON；出错时 stderr 是 `{"error": ...}`，退出码非零。

弹幕首选已有的弹弹play 剧集身份；用户要优酷弹幕、或弹弹play 没有时再用本技能。

## 命令

目标（TARGET）可以是：播放页链接 `https://v.youku.com/v_show/id_XNTk3MzA5NzgzMg==.html`、
`youku.com/video?vid=…`（这几种指向一集）；作品链接 `…?s=<showid>`、`…/id_z<showid>.html`（指向整部作品）；
也可以直接给 vid（以 `X` 开头，如 `XNTk3MzA5NzgzMg==`）或 20 位十六进制的 showid。

| 命令 | 作用 |
| --- | --- |
| `python3 <skill>/youku_danmaku.py episodes TARGET [--limit 60] [--offset 0]` | 作品信息和各集；给一集的链接或 vid 时另有 `requested_episode` |
| `python3 <skill>/youku_danmaku.py fetch VID或播放页链接 --out 文件.xml` | 这一集的弹幕写到新文件 |
| `python3 <skill>/youku_danmaku.py fetch 作品链接或showid --episode 3 --out 文件.xml` | 作品里 `index` 为 3 的那集 |

`--out` 必须是不存在的新文件，所在文件夹必须已存在；已有文件绝不覆盖。XML 放在 harness 的 `records/`
等输出目录，不要写进视频所在的共享目录。`fetch` 要逐分钟请求（一集约 20 多次，每次间隔约半秒），耗时十几到几十秒。
`--allow-partial`：有分段失败时仍写文件（默认不写，避免把残缺的弹幕池当完整的导入）。

## 输出

`episodes`：

- `show`：`show_id`、`title`、`subtitle`、`category`、`episode_count`（站点的总集数，可能含花絮）、`episode_updated`（已更新到第几集）、
  `completed`、`first_aired`、`url`。
- `episodes[]`：`index`（集号文字）、`title`、`vid`、`duration_seconds`（目录不给每集时长，列表里为 null；只有 `requested_episode` 有，`fetch` 会另外查）、`published`（目录没有，为 null）、`kind`（正片）、`paid`（站点原值，1 通常表示会员或付费，不保证准确）、
  `state`、`url`、`platformVideoId`（交给 `danmaku.import` 的值，等于 `vid`）。
- `platform`（固定 `youku`）、`requested_episode`、`total_episodes`（正片数）、`total_extras`（预告、花絮等未列出的条数）、`offset`、`returned`、`truncated`、`warnings`。

`fetch`：`path`（写好的文件绝对路径）、`format`（`bilibili_xml`）、`platform`（`youku`）、`platformVideoId`、`comments`（条数）、
`segments`（按分钟计划的段数）、`segments_failed`（失败的分钟及原因，空数组才算取全）、`bytes`、`episode`、`xml_note`；
0 条或有失败段时有 `warning`。

## 限制

- 优酷每分钟只给一部分弹幕（热门时段是抽样），按分钟取全也不是完整历史；`xml_note` 如实说明。
- 弹幕位置（顶部、底部、滚动）的对应是推测：只把 pos 1、2 当作顶部、底部，其余都是滚动。
- 优酷网页有验证码，脚本不抓网页，所以作品和分集目录来自播放器自己的 mtop 接口（匿名令牌，与弹幕同一个域名），只列正片分集的编号、标题和 vid，没有每集时长和发布时间；
  地区或版权限制时目录可能为空，脚本如实告诉你，不代表作品不存在。
- 会员集、受限集的弹幕能否读取以 `fetch` 结果为准；遇到验证挑战（RGV587）会如实报错，不绕过。
- 集号以优酷为准，可能与本地文件、弹弹play 或 TMDB 的集数不同（总集篇、分割放送、续季接着编号）。
- 串行请求，不要并发；被限流（HTTP 403/429）时停下来稍后再试。多集时逐集进行，不要连续抓很多集。

## 接下来

- 先确认作品、季和集与本地文件的对应，再导入；有歧义时保留候选并询问用户。
- 导入：先 `./nipa describe danmaku.import` 看实时参数，再把 `path` 交给 `danmaku.import`，`platform` 填 `youku`，
  `platformVideoId` 填输出里的 `platformVideoId`（即 vid），回读 `danmaku` 状态核对。
- 只在用户要求时准备弹幕；这一步不下载视频，也不建立订阅。
