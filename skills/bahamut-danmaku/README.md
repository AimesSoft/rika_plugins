# 巴哈姆特动画疯弹幕

让梨花给你在看的番剧补上[巴哈姆特动画疯](https://ani.gamer.com.tw)的弹幕。把某一集的链接或视频编号（sn）给她，
她会解析出这部作品的各集（集号、标题、sn），再把你要的那一集的公开弹幕存成 XML，交给 NipaPlay 导入到对应的那一集。

NipaPlay 自带弹弹play 弹幕；这个技能用在你想看动画疯的繁体弹幕，或者弹弹play 没有收录的时候。

## 可以这样问梨花

- “这一集用动画疯的弹幕：https://ani.gamer.com.tw/animeVideo.php?sn=53025”
- “把《青之芦苇》第二季前 3 集的动画疯弹幕导进来。”
- “动画疯这部番一共几集？”

## 数据来源

- 作品与各集：`https://ani.gamer.com.tw/animeVideo.php?sn=<sn>` 页面里的集数列表和时长
- 弹幕：`https://ani.gamer.com.tw/ajax/danmuGet.php`（表单参数 `sn`）

参考过的开源项目（只参考接口与字段含义，没有复制代码）：

- [Yooootsuba/ani-gamer-danmu](https://github.com/Yooootsuba/ani-gamer-danmu)（MIT）：`danmuGet.php` 的请求方式。
- [Tony15246/uosc_danmaku](https://github.com/Tony15246/uosc_danmaku)（MIT）：字段与转换思路。
- [miyouzi/aniGamerPlus](https://github.com/miyouzi/aniGamerPlus)（GPL-3.0，仅参考接口思路）：`position` 的含义。

都是公开页面和接口，不登录、不使用 Cookie，不绕过地区限制。

## 限制

- 弹幕没有发送时间，用户名只存哈希；新上架的集弹幕很少。
- 动画疯常限制地区：作者在香港出口的网络上测试可读，其他地区不保证，被限制时梨花会如实告诉你。
- 页面只列本季各集，其他季要用那一季的 sn 另查。
- 已有的同名文件不会被覆盖。

## 更新日志

### 1.1.0

- 弹幕字号：站点的小、普通、大分别写成 18、25、36（之前一律 25）；重复的弹幕编号只保留一条。
- 对照开源实现核对了位置编号（1 顶部、2 底部）与请求方式，没有其他改动。

### 1.0.0

- 首个版本：`episodes`（animeVideo.php 链接或 sn）、`fetch`（取某一集的公开弹幕，转成 B 站格式 XML）。
