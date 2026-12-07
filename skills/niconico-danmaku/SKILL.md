---
name: niconico-danmaku
description: 用户想要 niconico（ニコニコ动画，nicovideo.jp）视频的弹幕评论时使用；把 sm/nm/so 编号、watch 链接或 series 系列页解析成视频列表，再把某个视频的公开评论转成 B 站格式 XML 存成新文件，之后交给 danmaku.import。
---

# niconico 弹幕

只用 niconico 的匿名公开接口，不登录、不带 Cookie。`<skill>` 是本技能文件夹的绝对路径；
Windows 用 `python` 代替 `python3`。输出 UTF-8 JSON；出错时 stderr 是 `{"error": ...}`，退出码非零。

弹幕首选已有的弹弹play 剧集身份；用户明确要 niconico 的评论、或手上就是 niconico 视频时再用本技能。

## 命令

目标（TARGET）可以是 `sm9`、`nm123`、`so47117206`，`https://www.nicovideo.jp/watch/…`、`https://nico.ms/sm…`，
或 `series/1000`、`https://www.nicovideo.jp/series/1000`。

| 命令 | 作用 |
| --- | --- |
| `python3 <skill>/niconico_danmaku.py episodes series/1000 [--limit 60] [--offset 0]` | 列出系列里的各个视频 |
| `python3 <skill>/niconico_danmaku.py episodes sm47097733` | 查看一个视频（标题、时长、评论数、是否免费） |
| `python3 <skill>/niconico_danmaku.py fetch sm47097733 --out 文件.xml` | 这个视频的公开评论写到新文件 |
| `python3 <skill>/niconico_danmaku.py fetch series/1000 --episode 2 --out 文件.xml` | 系列里 `index` 为 2 的视频 |

`--include-owner` 把投稿者线程（多为空或脚本）也算上，一般不需要。
`--out` 必须是不存在的新文件，所在文件夹必须已存在；已有文件绝不覆盖。XML 放在 harness 的 `records/`
等输出目录，不要写进视频所在的共享目录。

## 输出

`episodes`：`series`（`series_id`、`title`、`owner`、`updated`）或 `video`（`video_id`、`title`、`channel`、`free`）；
`episodes[]`：`index`（系列内顺序，单个视频为 null）、`title`、`video_id`、`duration_seconds`、`published`、
`comment_count`（站上的总数）、`platform`（`niconico`）、`platformVideoId`；`total_episodes`、`offset`、`returned`、`truncated`。

`fetch`：`path`（写好的文件绝对路径）、`format`（`bilibili_xml`）、`platform`、`platformVideoId`、`comments`（写入条数）、
`threads[]`（`fork`、`comment_count_on_site`、`returned`、`added`）、`segments`（恒为 1）、`segments_failed`、`bytes`、`video`、`xml_note`；
系列取集时另有 `episode`；0 条时有 `warning`。

转换规则：`ue` 为顶部（mode 5）、`shita` 为底部（mode 4），其余滚动；`big`/`small` 为大小字号；颜色按命令里的颜色名或 `#rrggbb`，
会员专属颜色名按已知色表转换，未知的用白色。时间为评论在视频中的位置。主线程（`main`）里的多个线程合并后按评论 ID 去重；
简化评论线程（`easy`）不收。

## 限制

- 公开评论只是接口一次给出的一部分：新视频常见几百条中拿到七成，热门老视频（数百万条评论）只给几百条，不是全部历史评论。
- 地区：官方动画（`so` 开头）大多“只限日本”，在日本以外的网络（含本机实测）接口返回 `DOMESTIC_VIDEO`，脚本如实报错、不写文件，不绕过。
  所以本机只验证了用户投稿的视频（`sm`）和系列；官方动画（`so`）在日本网络下是否可用未验证。
- 需要登录、付费、会员、年龄限制或已删除的视频同样报错，不写文件。
- 评论的发送者是匿名哈希；站点集号与本地文件、弹弹play 或 TMDB 的集数无对应关系，系列顺序只是投稿顺序。
- 多个视频逐个串行获取，不要并发；被限流（HTTP 429/503）时停下来稍后再试。

## 接下来

- 先确认视频和本地文件的对应，再导入；有歧义时保留候选并询问用户。
- 导入：先 `./nipa describe danmaku.import` 看实时参数，再把 `path` 交给 `danmaku.import`，`platform` 填 `niconico`，
  `platformVideoId` 填输出里的 `platformVideoId`（如 `sm47097733`），回读 `danmaku` 状态核对。
- 只在用户要求时准备弹幕；这一步不下载视频，也不建立订阅。
