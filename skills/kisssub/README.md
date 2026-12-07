# 愛戀動漫

让梨花在[愛戀動漫](https://www.kisssub.org)找番剧资源。她按关键词或分类查站点的公开列表页和 RSS，
把候选的标题、磁力链接、大小、发布者、分类和发布时间拿给你看；对你感兴趣的一条，还能查文件列表。

技能只负责找，不会自己下载或订阅：下哪一个、要不要追番，都由你说了算。

## 可以这样问梨花

- “在愛戀動漫找找《青之芦苇》第二季第 10 集。”
- “愛戀動漫动画区最近有什么新发布？”
- “这个资源有多大，里面都有哪些文件？”
- “就下第一个。”（这时她才会交给 NipaPlay 的下载器）

## 数据来源

- 搜索与分类：`https://www.kisssub.org/search.php?keyword=…`、`https://www.kisssub.org/sort-<分类>-<页>.html`
- RSS：`https://www.kisssub.org/rss.xml`、`https://www.kisssub.org/rss-<关键词>.xml`
- 单个帖子：`https://www.kisssub.org/show-<hash>.html`

只读公开页面，不登录、不保存或使用 Cookie；每个命令只发一次请求。

## 限制

- RSS 只给最新 50 条，不能翻页，也没有大小；列表页可以翻页并给出大小。
- 没有做种数；字幕组只在标题里，没有单独字段。
- 磁力只含 info hash；RSS 里的种子链接指向第三方站点 v2.uploadbt.com，技能不会访问它。
- 站点在 Cloudflare 后面，遇到验证页会如实报错，不会绕过，也不会当作“没有资源”。

## 更新日志

### 1.0.0

- 首个版本：`search`（列表页，可翻页、按分类）、`rss`、`detail`、`categories`。
