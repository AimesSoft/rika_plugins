# 放送日程

让梨花回答“这部番播到第几集了”“下一集什么时候播”“这周都有哪些新番”。她查两个公开来源并分开列出：

- **AniList**：每一集的播出时间、下一集的时间、状态和总集数；“已播到第几集”由播出时间推算，并会注明。
- **Bangumi（bgm.tv）**：每周放送表（星期、条目、首播日期、评分），以及单个条目各集的播出日期。

两个来源的集数和时间可能不一致，技能只列出事实，不合并成结论；对应关系由梨花和你一起判断。

## 可以这样问梨花

- “《魔法少女育成计划 restart》现在播到第几集了？下一集几点？”
- “这周一都有哪些新番在播？”
- “AniList 和 Bangumi 对这部的集数一样吗？”

## 数据来源

- AniList：`https://graphql.anilist.co`（`Media`、`airingSchedules`、`nextAiringEpisode`）
- Bangumi：`https://api.bgm.tv/calendar`、`/v0/subjects/<id>`、`/v0/episodes`

都是公开接口，不登录、不使用 Cookie。

参考过 [TehNut/AniSchedule](https://github.com/TehNut/AniSchedule)（MIT）的 AniList 查询写法，只参考接口思路，没有复制代码；
Bangumi 接口说明参考官方文档 <https://bangumi.github.io/api/>。

## 限制

- 数据由社区维护，可能有误或延迟；AniList 的老番、长篇可能缺前几集的排期。
- Bangumi 放送表只有星期没有时刻，`air_date` 是条目首播日期。
- 播出时间是首播（日本电视或平台）时间，不等于字幕或资源出现的时间。
- 有频率限制，被限流时会如实报错。

## 更新日志

### 1.1.0

- `bangumi-subject` 增加 `broadcast_infobox`（条目页的放送开始、放送星期、电视台），并修正集数列表被截断时的 `episodes_truncated` 判断。

### 1.0.0

- 首个版本：`anilist`、`bangumi-calendar`、`bangumi-subject`。
