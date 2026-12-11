---
name: anime-airing-schedule
description: 用户问某部番剧播到第几集、下一集什么时候播、每集播出时间，或想看本周放送表时使用；查 AniList（每集播出时间、下一集）和 Bangumi 放送表（星期、条目、首播日期），两个来源分开给出，不合并结论。
---

# 放送日程

只取得外部事实：不下载、不订阅、不替用户选作品，也不在两个来源之间做匹配。`<skill>` 是本技能文件夹的绝对路径；
Windows 用 `python` 代替 `python3`。输出 UTF-8 JSON；出错时 stderr 是 `{"error": ...}`，退出码非零。

## 命令

| 命令 | 作用 |
| --- | --- |
| `python3 <skill>/anime_airing_schedule.py anilist 标题或AniList编号 [--pick N] [--limit 0]` | AniList：每集播出时间、下一集、推算的“已播到第几集” |
| `python3 <skill>/anime_airing_schedule.py bangumi-calendar [--weekday 1-7] [--limit 0]` | Bangumi 本周放送表（周一到周日，各条目 id、名称、首播日期、评分） |
| `python3 <skill>/anime_airing_schedule.py bangumi-subject 条目ID [--limit 0]` | 一个 Bangumi 条目及其正篇各集的 `airdate`（日期，无时刻） |

标题搜索有多个候选时，`anilist` 只返回 `candidates[]`（带 `pick` 序号和季、年份、状态），不会替用户选；
和用户确认后用 `--pick N` 或直接给 AniList 编号再查。`--limit N` 只显示最后 N 集；0 不截断。

## 输出

`anilist`（键 `anilist`，来源 `source_url` 为 graphql.anilist.co）：

- `media`：`anilist_id`、`mal_id`、三种标题、`format`、`status`（RELEASING、FINISHED、NOT_YET_RELEASED……）、`season`、`season_year`、`episodes_total`、`start_date`、`url`、`duration_minutes`。
- `next_episode`：`episode`、`airing_at`（UTC，ISO 8601）、`airing_at_unix`；没有则为 null。
- `aired_through_episode`：**推算值**，是已过播出时间的最大已排期集号；`aired_through_basis` 说明依据，`now` 是检查时刻。
- `schedule[]`：`episode`、`airing_at`、`airing_at_unix`、`aired`；`schedule_total`、`schedule_truncated`。
- `warnings`：AniList 排期缺集（长篇或老番常见，如缺第 1 到 4 集）、排期短于总集数等。有缺集时推算值可能偏低。

`bangumi-calendar`（键 `bangumi`，来源 `api.bgm.tv/calendar`）：`days[]`，每天有 `weekday`（1 周一到 7 周日）、`items[]`：
`bangumi_id`、`url`、`name`、`name_cn`、`air_date`（该条目首播日期，不是本周这一集）、`score`、`votes`、`rank`、`watching`。
放送表只给星期，没有几点播，星期按中国时间。

`bangumi-subject`：`id`、`name`、`name_cn`、`date`、`platform`、`eps`、`total_episodes`、`episodes_listed_total`、`broadcast_infobox`（条目页写的放送开始、放送星期、电视台原文，没有则为 null）、`episodes[]`（`sort`、`ep`、`airdate`、`name`、`name_cn`、`duration`）。

## 限制

- 两个来源各说各的：集号（总集篇、分割放送、续季接着编号）、播出日期（日本、中国大陆时区与网络放送的差别）都可能不同。**这些只是外部事实，对应关系由梨花自己判断**，不要把一个来源的数字当作另一个来源的结论。
- AniList 的时间是日本电视首播（或平台首播）时间的社区记录，不等于用户能看到的字幕版或资源出现的时间。
- 社区维护的数据可能有误、延迟；AniList 有频率限制（HTTP 429 时如实报错并带 Retry-After），不要连续抓取。
- 出错不等于“没有排期”；`NOT_YET_RELEASED` 或没有排期的条目会返回空 `schedule` 并说明。

## 接下来

- 只回答用户的问题；需要时把候选和两个来源的差别如实告诉用户。
- 要把确认过的集信息写入媒体库时，用 `media.library.ingest_episodes` 或 `media.identity.bind_batch`，先 `./nipa describe media.library.ingest_episodes`（或 `media.identity.bind_batch`）看实时参数；写入前由梨花自己核对作品、季和集号。
- 推荐不等于下载，订阅只在用户明确提出时处理；本技能不建立订阅，也不下载。
