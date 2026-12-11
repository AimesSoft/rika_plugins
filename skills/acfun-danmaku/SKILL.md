---
name: acfun-danmaku
description: 用户想要 AcFun（A 站，acfun.cn）番剧或视频的弹幕时使用；把 aa/ac 编号或 acfun.cn/bangumi、/v/ 链接解析成各集（含 videoId），再把某一集的公开弹幕转成 B 站格式 XML 存成新文件，之后交给 danmaku.import。
---

# AcFun 弹幕

只用 AcFun 公开页面和弹幕接口，不登录，不读用户的 Cookie。弹幕接口要求 AcFun 发给每个访客的匿名 `_did` Cookie，
脚本在本进程内存里取得并使用，不落盘。`<skill>` 是本技能文件夹的绝对路径；Windows 用 `python` 代替 `python3`。
输出 UTF-8 JSON；出错时 stderr 是 `{"error": ...}`，退出码非零。

弹幕首选已有的弹弹play 剧集身份；用户要 AcFun 弹幕、或弹弹play 没有时再用本技能。

## 命令

目标（TARGET）可以是 `aa6145679`（番剧）、`aa6145679_0_2171359`（番剧里的某一集，后两段是站点的分组和集 id）、
`ac4741185`、`ac4741185_2`（视频及其第 2 个分 P），或 `https://www.acfun.cn/bangumi/aa…`、`https://www.acfun.cn/v/ac…` 链接。

| 命令 | 作用 |
| --- | --- |
| `python3 <skill>/acfun_danmaku.py episodes TARGET [--limit 60] [--offset 0]` | 作品信息和各集（番剧的集，或视频的分 P） |
| `python3 <skill>/acfun_danmaku.py fetch aa6145679 --episode 3 --out 文件.xml` | 番剧里 `index` 为 `第3集` 的那集（写 `3`、`第3集`、标题都行） |
| `python3 <skill>/acfun_danmaku.py fetch aa6145679_0_2171359 --out 文件.xml` | 单集链接，直接取这一集 |
| `python3 <skill>/acfun_danmaku.py fetch ac4741185 --out 文件.xml` | 普通视频（有多个分 P 时用 `--episode N` 选） |

`--out` 必须是不存在的新文件，所在文件夹必须已存在；已有文件绝不覆盖。XML 放在 harness 的 `records/`
等输出目录，不要写进视频所在的共享目录。

## 输出

`episodes`：

- `work`：番剧有 `bangumi_id`、`title`、`status`（连载中、已完结）、`progress`、`last_episode`、`episode_count`、`url`；
  视频有 `ac_id`、`title`、`uploader`、`url`、`danmaku_total_reported`。
- `episodes[]`：`index`（AcFun 的集号文字，如 `第3集`；视频是分 P 序号）、`title`、`video_id`、`duration_seconds`、
  `published`、`vip`（番剧，是否标为付费）、`item_id`（番剧）、`platform`（固定 `acfun`）、`platform_video_id`（即 video_id，导入时用）。
- 番剧列表不带时长：只有打开的那一集（用 `aa…_…_…` 链接）才有 `duration_seconds`，其余为 null。
- 另有 `requested_episode`（给了单集链接时）、`total_episodes`、`offset`、`returned`、`truncated`、`warnings`。

`fetch`：`path`（写好的文件绝对路径）、`format`（`bilibili_xml`）、`platform`（`acfun`）、`platformVideoId`（videoId）、
`comments`（写入条数）、`returned_by_api`、`total_reported`（站点自称的总数）、`segments`（固定 1，弹幕一次取全）、
`segments_failed`（空数组）、`bytes`、`work`、`episode`、`xml_note`；0 条，或站点自称的总数多于返回数时有 `warning`。

## 限制

- 公开接口一次给出该集当前的普通弹幕池；站点显示的总数常常更大（含已删除的和特效弹幕），实测一个老视频只返回总数的约四分之一，
  所以 XML 不一定是全部历史弹幕，`total_reported` 与 `comments` 的差距如实报告。特效（高级）弹幕不取。
- 弹幕的颜色、顶部（5）、底部（4）样式和字号保留；其他样式按滚动处理。
- 弹幕时间是 AcFun 的毫秒位置；用户名只写成哈希。
- 付费集（`vip`）、受地区限制的作品也许能读到弹幕，也许读不到；以 `fetch` 结果为准，脚本不绕过任何限制。
- 集号以 AcFun 为准，可能与本地文件、弹弹play 或 TMDB 的集数不同。
- 不提供搜索；需要的话让用户给链接或编号。AcFun 的 `/a/aa…` 合辑页不是番剧，不支持。
- 多集时逐集串行获取，不要并发；被限流（HTTP 403/412/429）时停下来稍后再试。

## 接下来

- 先确认作品、季和集与本地文件的对应，再导入；有歧义时保留候选并询问用户。
- 导入：先 `./nipa describe danmaku.import` 看实时参数，再把 `path` 交给 `danmaku.import`，
  `platform` 填 `acfun`，`platformVideoId` 填输出里的 `platformVideoId`，回读 `danmaku` 状态核对。
- 只在用户要求时准备弹幕；这一步不下载视频，也不建立订阅。
