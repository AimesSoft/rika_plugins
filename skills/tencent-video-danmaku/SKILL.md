---
name: tencent-video-danmaku
description: 用户想要腾讯视频（v.qq.com）动漫、国漫、剧集的弹幕时使用；把 cover/page 链接、cid 或 vid 解析成各集（含 vid 和时长），再把某一集的公开弹幕取全并存成 B 站格式 XML 新文件，之后交给 danmaku.import。
---

# 腾讯视频弹幕

只用腾讯视频公开接口，不登录、不带 Cookie。`<skill>` 是本技能文件夹的绝对路径；
Windows 用 `python` 代替 `python3`。输出 UTF-8 JSON；出错时 stderr 是 `{"error": ...}`，退出码非零。

弹幕首选已有的弹弹play 剧集身份；用户要腾讯视频的弹幕、或弹弹play 没有时再用本技能。

## 命令

目标（TARGET）可以是 `https://v.qq.com/x/cover/<cid>.html`、`…/cover/<cid>/<vid>.html`、
`https://v.qq.com/x/page/<vid>.html`，或裸的 cid（15 位，如 `mzc002001zvj4ts`）、vid（11 位，如 `k4102ohstq2`）。

| 命令 | 作用 |
| --- | --- |
| `python3 <skill>/tencent_video_danmaku.py episodes TARGET [--all] [--limit 60] [--offset 0]` | 作品信息和各集；默认只列有集号的正片，`--all` 连预告、花絮一起列 |
| `python3 <skill>/tencent_video_danmaku.py fetch k4102ohstq2 --out 文件.xml` | 这个 vid 的弹幕写到新文件 |
| `python3 <skill>/tencent_video_danmaku.py fetch mzc002001zvj4ts --episode 3 --out 文件.xml` | 作品里集号为 3 的那集 |

`--out` 必须是不存在的新文件，所在文件夹必须已存在；已有文件绝不覆盖。XML 放在 harness 的 `records/`
等输出目录，不要写进视频所在的共享目录。弹幕按 30 秒一段逐段串行读取（每段间隔约 0.4 秒），一集约 40 到 60 次请求，耗时半分钟左右。

## 输出

`episodes`：

- `season`：`cid`、`title`、`year`、`first_aired`、`total_episodes`（官方标称总集数，未开播时可能为 null）、`area`、`genres`、
  `vip_tag`、`update_note`（更新时间说明）、`description`、`url`。
- `episodes[]`：`index`（集号文字，非正片为 null）、`title`、`vid`、`duration_seconds`、`kind`（正片、预告、花絮）、
  `badge`（如 VIP、限免、预告）、`platform`（固定 `qq`）、`platformVideoId`（等于 `vid`）。
- 用 vid 或带 vid 的链接查询时另有 `requested_episode`；`total_episodes`（已列出的正片数）、`total_extras`、`offset`、`returned`、`truncated`；`warnings`。

`fetch`：`path`（写好的文件绝对路径）、`format`（`bilibili_xml`）、`platform`、`platformVideoId`、`comments`（条数）、
`segments`（分段数）、`segments_failed`（失败而缺失的分段名，空数组才表示完整）、`bytes`、`episode`（用 `--episode` 时）、`xml_note`；
有缺段或 0 条时有 `warnings`。

## 限制

- 公开接口给的是该视频当前的弹幕池，按时间分段取全，但不保证包含全部历史弹幕或被平台筛掉的弹幕。
- 字号固定 25；样式里 position 为 2 的写成顶部（mode 5）、3 的写成底部（mode 4），其余为滚动（mode 1）；颜色取纯色，渐变弹幕取渐变的第一个色标；公开数据没有匿名发送者，用户哈希写 0。
- 长剧（如 200 多集的国漫）的剧集列表是按 30 集一页的标签页，`episodes` 会逐页取全。
- 有分段失败时脚本重试一次，仍失败的列在 `segments_failed`，XML 照写但不完整，要如实告诉用户；全部分段失败则不写文件。
- 不同网络看到的目录可能不同：作品被地区限制或下架时接口返回空或报错，不代表作品不存在。会员集的弹幕池可读，是否能播放不在本技能范围。
- 未开播的作品 `episodes` 只有预告；集号以腾讯为准，可能与本地文件、弹弹play 或 TMDB 的集数不同（分季、续集接着编号）。
- 多集时逐集串行获取，不要并发；被限流（HTTP 403/429）时停下来稍后再试。

## 接下来

- 先确认作品、季和集与本地文件的对应，再导入；有歧义时保留候选并询问用户。
- 导入：先 `./nipa describe danmaku.import` 看实时参数，再把 `path` 交给 `danmaku.import`，`platform` 填 `qq`，
  `platformVideoId` 填输出的 `platformVideoId`（即 vid），回读 `danmaku` 状态核对。
- 只在用户要求时准备弹幕；这一步不下载视频，也不建立订阅。
