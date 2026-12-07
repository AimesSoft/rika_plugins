# Tokyo Toshokan

让梨花在 [Tokyo Toshokan](https://www.tokyotosho.info) 找日本动画、漫画、音乐等 BT 资源。她按关键词或分类查站点的公开 RSS，
把候选的标题、磁力链接、种子链接、发布者、大小和发布时间拿给你看。

技能只负责找，不会自己下载或订阅：下哪一个、要不要追番，都由你说了算。

## 可以这样问梨花

- “在 Tokyo Toshokan 找找 Erai-raws 发的 Yozakura-san 最新一集。”
- “Tokyo Toshokan 上最近有什么新的动画资源？”
- “就下第一个。”（这时她才会交给 NipaPlay 的下载器）

## 数据来源

- `https://www.tokyotosho.info/rss.php`（`terms` 关键词、`filter` 分类参数）

只读公开 RSS，不登录、不读取任何账号或 Cookie；每个命令只发一次请求。站点的网页搜索（`search.php`）和详情页
（`details.php`）有 Cloudflare 验证，技能不会去通过它们。

## 限制

- RSS 一次最多约 150 条，没有翻页，也没有做种数；大小只有站点给的文字。
- 种子链接指向 nyaa.si 等第三方站点，技能不访问它们。
- 不给分类时结果里会混有成人类别。
- 从标题推测的字幕组、集数、分辨率只是线索，可能猜错。

## 更新日志

### 1.0.0

- 首个版本：`search`（RSS 搜索，可按分类过滤）、`categories`。
