---
name: mgtv-danmaku
description: 用户想要芒果TV（mgtv.com）动漫、国漫或剧集的弹幕时使用；把 www.mgtv.com/b/…、/l/…、/h/… 链接或 cid、vid 编号解析成各集（含 vid 和时长），再把某一集的公开弹幕转成 B 站格式 XML 存成新文件，之后交给 danmaku.import。
---

# 芒果TV 弹幕

只用芒果TV 公开接口，不登录、不带 Cookie。`<skill>` 是本技能文件夹的绝对路径；
Windows 用 `python` 代替 `python3`。输出 UTF-8 JSON；出错时 stderr 是 `{"error": ...}`，退出码非零。

弹幕首选已有的弹弹play 剧集身份；用户要芒果TV 的弹幕、或弹弹play 没有时再用本技能。

## 命令

目标（TARGET）可以是 `https://www.mgtv.com/b/<cid>/<vid>.html`（单集）、`https://www.mgtv.com/l/<cid>.html` 或
`/h/<cid>.html`（作品）、`cid906333`、`vid24731586`，或裸数字（7 位以内按 cid，8 位按 vid）。

| 命令 | 作用 |
| --- | --- |
| `python3 <skill>/mgtv_danmaku.py episodes TARGET [--limit 60] [--offset 0]` | 作品信息和各正片集（不含花絮） |
| `python3 <skill>/mgtv_danmaku.py fetch https://www.mgtv.com/b/906333/24731586.html --out 文件.xml` | 这一集的弹幕写成 XML（也可用 `vid24731586`） |
| `python3 <skill>/mgtv_danmaku.py fetch cid906333 --episode 3 --out 文件.xml` | 作品里 `index` 为 3 的那集（`第3集` 也行） |

`--out` 必须是不存在的新文件，所在文件夹必须已存在；已有文件绝不覆盖。XML 放在 harness 的 `records/`
等输出目录，不要写进视频所在的共享目录。

## 输出

`episodes`：

- `work`：`cid`、`title`、`type`、`requires_vip`、`schedule`（更新时间说明）、`declared_total`（站点标称总集数）、
  `aired_episodes`（已上线的正片集数）、`url`。
- `episodes[]`：`index`（芒果TV 的集号文字）、`title`、`vid`、`duration_seconds`、`vip`、`published`、
  `platform`（固定 `mgtv`）、`platform_video_id`（即 vid，导入时用）。
- 用 vid 或单集链接查询时另有 `requested_episode`；`total_episodes`、`offset`、`returned`、`truncated`；`warnings`。

`fetch`：`path`（写好的文件绝对路径）、`format`（`bilibili_xml`）、`platform`（`mgtv`）、`platformVideoId`（vid）、
`cid`、`comments`（条数）、`segments`（读取的分钟段数）、`segments_failed`（失败的段及原因，空数组才算读全）、
`capped_minutes`（触到每分钟上限、只是抽样的分钟序号）、`site_reported_count`（芒果TV 自己给的总数，如 `999+`；没有则为 null）、
`bytes`、`work`、`episode`、`xml_note`；有失败段、触顶或 0 条时有 `warning`。

## 限制

- 弹幕按分钟分段读取（每段一次请求，段间停顿）。实测繁忙的分钟每段最多约 355 条（`capped_minutes` 会列出）；芒果TV 自己的静态 CDN 分段给出的是同一批，没有更全的公开来源，所以热门老番的 XML 是抽样而不是全量；
  新番弹幕池本来就小，0 到几条都是常见的（已核对：`rdbarrage`、`cdn/opbarrage` 与 CDN 分段返回同样的条目，`getctlbarrage` 对这些新番也不给 `barrage_count`），如实报告即可，不代表出错。
- 芒果TV 的条目只有时间和文字：XML 里统一写成白色、滚动、25 号字，原有的颜色、顶部或底部样式无从得知。
- 有失败段时 `segments_failed` 非空，XML 不完整；全部失败时报错且不写文件。
- 会员集、受地区限制的作品也许能读到弹幕，也许读不到；以 `fetch` 结果为准，脚本不绕过任何限制。
- 集号以芒果TV 为准，可能与本地文件、弹弹play 或 TMDB 的集数不同；花絮（`short`）不列出。
- 多集时逐集串行获取，不要并发；被限流（HTTP 403/412/429）时停下来稍后再试。

## 接下来

- 先确认作品、季和集与本地文件的对应，再导入；有歧义时保留候选并询问用户。
- 导入：先 `./nipa describe danmaku.import` 看实时参数，再把 `path` 交给 `danmaku.import`，
  `platform` 填 `mgtv`，`platformVideoId` 填输出里的 `platformVideoId`（vid），回读 `danmaku` 状态核对。
- 只在用户要求时准备弹幕；这一步不下载视频，也不建立订阅。
