---
name: bahamut-danmaku
description: 用户想要巴哈姆特动画疯（ani.gamer.com.tw，台湾正版动画站）番剧的弹幕时使用；把 animeVideo.php?sn= 链接或视频 sn 解析成该作品各集（含 sn 和时长），再把某一集的公开弹幕存成 B 站格式 XML 新文件，之后交给 danmaku.import。
---

# 巴哈姆特动画疯弹幕

只用动画疯的公开页面和接口，不登录、不带 Cookie。`<skill>` 是本技能文件夹的绝对路径；
Windows 用 `python` 代替 `python3`。输出 UTF-8 JSON；出错时 stderr 是 `{"error": ...}`，退出码非零。

弹幕首选已有的弹弹play 剧集身份；用户要动画疯弹幕（繁体、台湾用户）、或弹弹play 没有时再用本技能。

## 命令

目标（TARGET）是 `https://ani.gamer.com.tw/animeVideo.php?sn=53025` 这样的链接，或直接给视频 sn（`53025`）。
注意 sn 是**每一集**的编号；`animeRef.php?sn=` 是系列资料页，不是视频，不支持。

| 命令 | 作用 |
| --- | --- |
| `python3 <skill>/bahamut_danmaku.py episodes TARGET [--limit 60] [--offset 0]` | 这一集所在作品的各集 |
| `python3 <skill>/bahamut_danmaku.py fetch TARGET --out 文件.xml` | 这一集的弹幕写到新文件 |
| `python3 <skill>/bahamut_danmaku.py fetch TARGET --episode 3 --out 文件.xml` | 同一作品里 `index` 为 3 的那集 |

`--out` 必须是不存在的新文件，所在文件夹必须已存在；已有文件绝不覆盖。XML 放在 harness 的 `records/`
等输出目录，不要写进视频所在的共享目录。

## 输出

`episodes`：

- `work`：`title`（作品名，如“青之蘆葦 第二季”）、`requested_title`、`uploaded`（给定那集的上架时间）。
- `requested_episode`：给定那一集；`episodes[]`：`index`（集号文字，如 `1`、`特別篇`）、`title`、`sn`、
  `duration_seconds`（只有读过页面的那一集有值，其余为 null）、`section`、`url`、`platformVideoId`（交给 `danmaku.import` 的值，等于 `sn`）。
- `platform`（固定 `bahamut`）、`total_episodes`、`offset`、`returned`、`truncated`、`warnings`。
- 页面只列这个作品（本季）的各集；其他季是另外的作品，要用那一季任意一集的 sn 再查。单集作品只会列出它自己。

`fetch`：`path`（写好的文件绝对路径）、`format`（`bilibili_xml`）、`platform`（`bahamut`）、`platformVideoId`（sn）、
`comments`（条数）、`segments`（固定 1，整集一次取回）、`segments_failed`、`bytes`、`work`、`episode`、`xml_note`；0 条时有 `warning`。

## 限制

- 弹幕接口一次给出该集当前的弹幕池，没有发送时间（XML 的发送时间写 0），用户名只存哈希；不保证是全部历史。
- 位置：顶部、底部分别写成 B 站的 5、4，其余是滚动；字号按站点的 size 写成 18（小）、25（普通）、36（大），颜色取站点的 `#RRGGBB`。文字保持繁体原文，不转换。
- 新上架的集弹幕很少甚至为 0（如当天上架的一集只有十几条），0 条会如实报告。
- 动画疯视频播放常限台湾等地区。本技能作者在香港出口的网络上实测，目录页和弹幕接口都可读取；
  你所在的网络可能不同：被限制时页面会跳转到别处或没有内容，脚本如实报错，不代表作品不存在。
- 不存在的 sn 会报“没有视频页”；要求登录才能看的内容不支持。
- 集号以动画疯为准，可能与本地文件、弹弹play 或 TMDB 的集数不同。
- 串行请求，一集只有两三次请求；被限流（HTTP 403/429）时停下来稍后再试，多集时逐集进行。

## 接下来

- 先确认作品、季和集与本地文件的对应，再导入；有歧义时保留候选并询问用户。
- 导入：先 `./nipa describe danmaku.import` 看实时参数，再把 `path` 交给 `danmaku.import`，`platform` 填 `bahamut`，
  `platformVideoId` 填输出里的 `platformVideoId`（即 sn），回读 `danmaku` 状态核对。
- 只在用户要求时准备弹幕；这一步不下载视频，也不建立订阅。
