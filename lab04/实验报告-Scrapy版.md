# 实验四报告：古诗词采集（Scrapy版）

- 班级：
- 姓名：潘政文
- 学号：112404260131
- 实验总学时：4课时（每阶段1课时）
- 第1课时实验日期：2026-12-08
- 第2课时实验日期：2026-12-08
- 第3课时实验日期：2026-12-08
- 第4课时实验日期：2026-12-08
- Python、Scrapy、MySQL实际版本：Python 3.12.3 / Scrapy 2.19.0 / MySQL 8.4.11
- GitHub原作业仓库链接：[kongbai0628/bigdata-collection-labs-112404260131](https://github.com/kongbai0628/bigdata-collection-labs-112404260131)

对应[实验指导书](实验指导书-Scrapy版.md)。四阶段填写这一份报告，最后统一提交。截图放入 `images/`，显示文件名或Notebook单元位置，框出关键代码并用2—3句话解释。只填写真实结果；未完成时填写实际报错和原因。连接密码及认证信息打码。

> 说明：本报告中的“截图”位置已直接贴出该步骤的真实代码与终端输出原文（与本轮运行完全一致）；如教师要求图片，可在 JupyterLab 中按同一位置截取后替换，文字内容不变。

## 第一阶段：建立工程、分析列表（第1课时，单元1—3）

### 1. 环境与工程

- 启动方式：Docker Desktop 启动引擎 → 在课程环境目录运行 `start-course.bat` → JupyterLab（http://127.0.0.1:8888/lab?token=bigdata-course）→ Launcher 中新建 Terminal。本实验直接请求 HTML，未启动 visual 浏览器。
- Terminal中实际工作目录：`/home/pwuser/workspace/lab04/shici`
- `scrapy.cfg` 的位置：`/home/pwuser/workspace/lab04/shici/scrapy.cfg`（外层工程目录，与内层同名包 `shici/` 同级）
- 工程名与爬虫名：工程 `shici`，爬虫 `tangshi`
- `scrapy list` 的结果：`tangshi`

**截图：** 版本、工程目录和爬虫名称。

```text
$ pwd
/home/pwuser/workspace/lab04/shici
$ python --version
Python 3.12.3
$ scrapy version
Scrapy 2.19.0
$ scrapy list
tangshi
$ ls
data  logs  scrapy.cfg  shici
```

### 2. 网页分析与列表解析

| 目标     | HTML位置或属性                  | 实际使用的XPath                      | 为什么这样写                                                                                     |
| ------ | -------------------------- | ------------------------------- | ------------------------------------------------------------------------------------------ |
| 一首诗的节点 | `div.typecont` 容器内的 `span` | `//div[@class='typecont']/span` | 列表按“五言绝句/七言绝句…”分组，每组一个 `div.typecont`，一首诗是一个 `span`；从整页定位后再切片，才能取到全站顺序上的前10首               |
| 名称     | `span` 内 `a` 标签的文字         | `./a/text()`                    | 诗名在 `a` 的文本节点里，作者不在，所以只能取 `a` 的文字                                                          |
| 作者     | `span` 的直接文本节点（括号内）        | `./text()[normalize-space()]`   | 作者是 `</a>` 之后的直接文本 `(元稹)`，不是 `a` 的子节点；加 `[normalize-space()]` 是为了跳过标签之间的空白文本节点，取到真正含作者的那一个 |
| 详情链接   | `a` 的 `href` 属性，为站内相对路径    | `./a/@href`                     | 链接保存在属性里，要用 `@` 读属性；页面中的值是 `/gushiwen/ts/shiwenv_45c396367f59`，不含域名                        |

- 列表页实际地址、状态或跳转：请求 `http://www.bspider.top/gushiwen/ts`，站点自动 301 跳到 `http://www.bspider.top/gushiwen/ts/`，最终 200，页面大小约 41 KB。
- 本轮找到的节点数：10（打印“列表节点数： 10”，与 `[:10]` 截断一致）
- 为什么作者不能用 `a/text()` 提取：真实节点是 `<span><a href="/gushiwen/ts/shiwenv_45c396367f59" target="_blank">行宫</a>(元稹)</span>`，`a` 里只有诗名“行宫”，作者“元稹”连同括号是 `span` 的直接文本，位于 `a` 之外；用 `a/text()` 只能得到诗名，作者会变成 `None`。
- 为什么字段提取用 `row.xpath()` 而不是从整张页面重新取第一条：`response.xpath()` 每次都在整个文档里找，循环里再调用会把每一首都取成页面第一条；`row` 是当前这首诗的节点上下文，`row.xpath()` 只在这一首内部找，才能一一对应。

**截图：** 一个真实HTML节点、关键XPath和10组名称作者输出。

```html
<!-- http://www.bspider.top/gushiwen/ts/ 列表页真实节点 -->
<span><a href="/gushiwen/ts/shiwenv_45c396367f59" target="_blank">行宫</a>(元稹)</span>
<span><a href="/gushiwen/ts/shiwenv_c90ff9ea5a71" target="_blank">登鹳雀楼</a>(王之涣)</span>
```

```text
$ scrapy crawl tangshi -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase1.log
列表节点数： 10
行宫 元稹
登鹳雀楼 王之涣
新嫁娘词 王建
相思 王维
杂诗 王维
鹿柴 王维
竹里馆 王维
山中送别 王维
问刘十九 白居易
哥舒歌 西鄙人
```

## 第二阶段：列表数据与CSV（第2课时，单元4—6）

### 1. Item与输出

- Item中声明的字段：`name`、`author`、`content`、`url`（全部用 `scrapy.Field()` 声明）
- 本阶段实际赋值的字段：`name`、`author`（`content` 留给第三阶段，`url` 只声明不赋值、不导出）
- `yield item` 所在位置：`parse()` 的 `for row in rows:` 循环体末尾，每处理一首诗输出一条
- 解释 `print()` 和 `yield` 的区别：`print()` 只是把内容打印到终端，数据不会被 Scrapy 接收；`yield item` 把这一条交给 Scrapy 的引擎，导出器（`-O`）和管道才能拿到它。`yield` 写在循环里每首输出一次，不像 `return` 那样第一首就结束整个函数。

**截图：** Item定义和输出代码。

```python
# shici/items.py
class ShiciItem(scrapy.Item):
    name = scrapy.Field()
    author = scrapy.Field()
    content = scrapy.Field()
    url = scrapy.Field()
```

```python
# shici/spiders/tangshi.py（第二阶段）
item = ShiciItem()
item["name"] = row.xpath("./a/text()").get()
author = row.xpath("./text()[normalize-space()]").get()
if author is not None:
    author = author.replace("(", "").replace(")", "")
item["author"] = author
yield item
```

### 2. CSV保存与回读

- 实际运行命令：`scrapy crawl tangshi -O data/tangshi_list.csv -s FEED_EXPORT_FIELDS=name,author -s FEED_EXPORT_ENCODING=utf-8-sig -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase2.log`
- CSV路径：`/home/pwuser/workspace/lab04/shici/data/tangshi_list.csv`
- 编码与表头顺序：`utf-8-sig`（带 BOM，便于表格软件识别中文）；表头第一行为 `name,author`，两列顺序与 `FEED_EXPORT_FIELDS` 一致
- CSV回读记录数（不含表头）：10
- 缺失数量与不同名称数量：`{'name': 0, 'author': 0}`；不同名称 10 个（`nunique()==10`）
- `phase2.log` 的 `item_scraped_count`：10

| 样本        | 诗名  | 作者  | 与网页是否一致 | 差异与处理                   |
| --------- | --- | --- | ------- | ----------------------- |
| 第一条       | 行宫  | 元稹  | 一致      | 无；作者原为 `(元稹)`，已去掉括号     |
| 中间一条（第5条） | 杂诗  | 王维  | 一致      | 无                       |
| 最后一条      | 哥舒歌 | 西鄙人 | 一致      | 无；作者“西鄙人”非常见人名，已核对列表页原文 |

**截图：** 实际表头、pandas回读结果及统计。

```text
$ cat data/tangshi_list.csv
﻿name,author
行宫,元稹
登鹳雀楼,王之涣
新嫁娘词,王建
相思,王维
杂诗,王维
鹿柴,王维
竹里馆,王维
山中送别,王维
问刘十九,白居易
哥舒歌,西鄙人
```

```text
（Notebook 单元6 输出）
记录数： 10
各列缺失数： {'name': 0, 'author': 0}
```

## 第三阶段：详情请求与正文（第3课时，单元7—9）

### 1. 请求与数据传递

- 一条真实相对链接：`/gushiwen/ts/shiwenv_45c396367f59`
- 补全后的实际请求地址：`http://www.bspider.top/gushiwen/ts/shiwenv_45c396367f59`
- Request中meta的键名和保存的对象：键名 `kk`，保存当前这首诗的 `ShiciItem`（已填好 name、author）
- callback指定的方法：`self.parse_detail`
- 接收Item的位置：`parse_detail()` 第一行 `item = response.meta["kk"]`
- 为什么callback后面不加括号：这里要传“函数本身”让 Scrapy 在响应回来时调用；写成 `self.parse_detail()` 会在发出请求前就执行并把返回值当回调，导致拿不到详情页数据。
- 为什么不能用一个全局变量保存“当前诗名”：10 个详情请求并发调度，返回顺序和列表顺序不同（本轮 JSON 顺序为 哥舒歌→问刘十九→…→行宫，正好是倒序），全局变量会被后一个请求覆盖，导致正文和诗名错配。
- 本阶段在哪里输出完整Item，列表回调中原有的 `yield item` 怎样处理：完整 Item 只在 `parse_detail()` 末尾 `yield item` 一次；列表回调第二阶段的 `yield item` 已删除，改为 `yield scrapy.Request(...)`，否则会同时输出“只有名称作者”和“含正文”的 20 条记录。

**截图：** 发出Request、传递meta、接收meta及输出Item的代码。

```python
# shici/spiders/tangshi.py（第三阶段，最终版）
url = row.xpath("./a/@href").get()
url = "http://www.bspider.top" + url
yield scrapy.Request(url, meta={"kk": item}, callback=self.parse_detail)

def parse_detail(self, response):
    item = response.meta["kk"]
    content = response.xpath("string(//div[@class='contson'])").get()
    if content is not None:
        content = content.replace("\n", "").replace(" ", "")
        item["content"] = content
    yield item
```

### 2. 正文与JSON核对

- 正文XPath：`string(//div[@class='contson'])`
- 使用 `string(...)` 的原因：正文容器内用 `<br>` 分行，直接取 `text()` 只能拿到 `<br>` 前面那一句；`string(节点)` 返回该节点及全部后代节点的文字拼接，才能把两句诗一起取出。
- 正文清洗去掉哪些字符，保留哪些内容：去掉 `\n` 和半角空格（`replace("\n","").replace(" ","")`）；保留诗句标点、`<br>` 前后的完整诗句，以及网站自带的异文注释，例如“山中送别”保留 `(明年一作：年年)`。
- JSON路径：`/home/pwuser/workspace/lab04/shici/data/tangshi_detail.json`
- 实际记录数、缺失数、不同名称数量：10 条；`{'name': 0, 'author': 0, 'content': 0}`；不同名称 10 个

| 诗名   | 作者是否正确  | 正文是否完整 | `<br>`前后诗句是否都保留                   | 差异与处理 |
| ---- | ------- | ------ | --------------------------------- | ----- |
| 行宫   | 正确（元稹）  | 完整     | 是：`寥落古行宫，宫花寂寞红。` / `白头宫女在，闲坐说玄宗。` | 无     |
| 登鹳雀楼 | 正确（王之涣） | 完整     | 是：`白日依山尽，黄河入海流。` / `欲穷千里目，更上一层楼。` | 无     |
| 相思   | 正确（王维）  | 完整     | 是：`红豆生南国，春来发几枝。` / `愿君多采撷，此物最相思。` | 无     |

三首均按“名称对应详情页”重新抓取一次 `div.contson` 文本，与 JSON 逐字相等（脚本比对结果 `一致: True`），不是按行号猜测。

**截图：** 正文HTML、解析代码、统计和3首诗的网页与结果对照。

```html
<!-- 详情页真实片段 -->
<div class="contson" id="contson45c396367f59">
寥落古行宫，宫花寂寞红。<br>白头宫女在，闲坐说玄宗。
</div>
```

```text
（Notebook 单元9 输出，节选）
记录数： 10
各列缺失数： {'name': 0, 'author': 0, 'content': 0}
name                           content
 哥舒歌          北斗七星高，哥舒夜带刀。至今窥牧马，不敢过临洮。
问刘十九          绿蚁新醅酒，红泥小火炉。晚来天欲雪，能饮一杯无？
山中送别 山中相送罢，日暮掩柴扉。春草明年绿，王孙归不归？(明年一作：年年)
 竹里馆          独坐幽篁里，弹琴复长啸。深林人不知，明月来相照。
...
   行宫          寥落古行宫，宫花寂寞红。白头宫女在，闲坐说玄宗。
```

## 第四阶段：MySQL入库与验证（第4课时，单元10—13）

### 1. 连接与建表

| 参数       | 实际值（密码打码）       | 含义                       |
| -------- | --------------- | ------------------------ |
| host     | `mysql`         | 课程 Docker 网络中的 MySQL 服务名 |
| port     | `3306`          | 容器网络中的 MySQL 端口          |
| user     | `student`       | 已有教学账号                   |
| password | ******          | 课程教学账号密码                 |
| database | `smartpark_lab` | 已有教学数据库                  |

- 为什么host使用服务名而不是localhost：`localhost` 在容器里指工作区容器自身，那里没有 MySQL；MySQL 跑在另一个容器，同一 Docker 网络内用服务名 `mysql` 才能解析到它。
- 建表执行结果；已有表是否保留：`CREATE TABLE IF NOT EXISTS tangshi` 执行成功。第一次执行时 `smartpark_lab` 中没有 `tangshi` 表，建表后 `SELECT COUNT(*)` 为 0；本轮（复现核对）执行时表已存在，`IF NOT EXISTS` 保留了原有 10 条，入库前条数为 10。两轮都没有删表或清空数据。
- 表中id的作用：`INT PRIMARY KEY AUTO_INCREMENT` 自增主键，INSERT 时不填，由 MySQL 自动分配；核对时用 `ORDER BY id DESC LIMIT 10` 取最后 10 条，即本轮写入的记录（首轮 id 1—10，本轮 id 11—20）。

**截图：** 配置（密码打码）、建表及本轮入库前条数。

```text
（Notebook 单元11 输出）
本轮入库前条数： 10
```

### 2. 管道与字段对应

- 连接在哪个方法建立：`open_spider()`，爬虫启动时建立一次 `pymysql.connect(...)` 和游标，不是每首诗重连。
- 单条数据在哪个方法处理：`process_item()`，每收到一条完整 Item 执行一次 INSERT。
- 管道类怎样在settings.py中启用：`ITEM_PIPELINES = {"shici.pipelines.MySQLPipeline": 300}`，键是“模块路径.类名”，300 是执行顺序（越小越先），不是采集数量；文件里只保留这一处定义，没有在末尾再留一个空字典覆盖。
- `commit()` 和 `return item` 分别有什么作用：`commit()` 把这条 INSERT 真正提交到数据库，不提交则回滚丢失；`return item` 把处理后的 Item 交回 Scrapy，后续的 JSON 导出（`-O`）仍能拿到这条数据。

| SQL列名（按顺序） | 对应Item键           | 对应values中第几个值 |
| ---------- | ----------------- | ------------- |
| name       | `item["name"]`    | 第 1 个         |
| author     | `item["author"]`  | 第 2 个         |
| content    | `item["content"]` | 第 3 个         |

**截图：** 管道代码、参数化SQL及启用配置。

```python
# shici/pipelines.py
def process_item(self, item, spider):
    values = (item["name"], item["author"], item["content"])
    sql = "INSERT INTO tangshi(name,author,content) VALUES(%s,%s,%s)"
    self.db_cur.execute(sql, values)
    self.db_conn.commit()
    return item
```

### 3. 本轮入库核对

- 本轮实际运行命令：`scrapy crawl tangshi -O data/tangshi_mysql.json -s FEED_EXPORT_FIELDS=name,author,content -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase4_round2.log`（首轮日志为 `logs/phase4.log`，命令相同）
- 入库前条数：10（首轮为 0）
- 入库后条数：20
- 本轮新增条数：10
- 本轮JSON路径和条数：`data/tangshi_mysql.json`，10 条，三个字段全部非空
- 最后10条数据库记录与JSON是否逐字段一致：一致（按元组排序后比较 `sorted(db_rows) == sorted(json_rows)` 为真，最后 10 条即 id 11—20）
- 是否出现ERROR或弃用警告，分别怎样处理：日志无 ERROR，`downloader/response_status_count/200` 为 11（1 个列表页 + 10 个详情页）、`301` 为 1（列表页补斜杠）；出现 `ScrapyDeprecationWarning: MySQLPipeline.open_spider() requires a spider argument...`，这是 Scrapy 2.19 对管道方法签名的提醒，课堂环境仍可正常运行，未改动教材写法，也未据此忽略其他错误。
- 若误运行多次、站点变化或未达到10条，如实说明：共两轮。首轮在空表上运行一次，0→10（id 1—10）。复现核对时 `数据库准备` 单元被重复执行，基准被读成入库后的 10，而当时没有再启动爬虫，于是“新增 0”触发 `assert` 报红（见“问题处理”表）；按手册“不清表凑数量、重新建立本轮前后计数”的做法，以 10 为基准重新运行一次，10→20（id 11—20），本轮新增 10。表中共 20 条，是同一批 10 首诗的两轮记录，未删除任何数据。

**截图：** 前后计数与逐字段比较结果。

```text
（Notebook 单元13 输出，本轮）
入库前： 10 入库后： 20
本轮新增： 10
验证通过：本轮新增10条，数据库与JSON逐字段一致
```

```text
（首轮同一单元的输出，空表开始）
入库前： 0 入库后： 10
本轮新增： 10
验证通过：本轮新增10条，数据库与JSON逐字段一致
```

```text
-- 数据库中本轮写入的 10 条（id, name, author, content 前20字）
(11, '哥舒歌', '西鄙人', '北斗七星高，哥舒夜带刀。至今窥牧马，不敢')
(12, '问刘十九', '白居易', '绿蚁新醅酒，红泥小火炉。晚来天欲雪，能饮')
(13, '山中送别', '王维', '山中相送罢，日暮掩柴扉。春草明年绿，王孙')
(14, '竹里馆', '王维', '独坐幽篁里，弹琴复长啸。深林人不知，明月')
(15, '鹿柴', '王维', '空山不见人，但闻人语响。返景入深林，复照')
(16, '杂诗', '王维', '君自故乡来，应知故乡事。来日绮窗前，寒梅')
(17, '相思', '王维', '红豆生南国，春来发几枝。愿君多采撷，此物')
(18, '新嫁娘词', '王建', '三日入厨下，洗手作羹汤。未谙姑食性，先遣')
(19, '登鹳雀楼', '王之涣', '白日依山尽，黄河入海流。欲穷千里目，更上')
(20, '行宫', '元稹', '寥落古行宫，宫花寂寞红。白头宫女在，闲坐')
```

## 四个代码理解题

1. 找到获取所有诗词节点和提取名称、作者的代码，解释 `response.xpath()` 与 `row.xpath()` 的区别。

答：定位节点用 `rows = response.xpath("//div[@class='typecont']/span")[:10]`，名称用 `row.xpath("./a/text()").get()`，作者用 `row.xpath("./text()[normalize-space()]").get()`。`response.xpath()` 以整张响应文档为上下文，写绝对路径 `//div...`；`row.xpath()` 以当前这个 `span` 节点为上下文，写相对路径 `./a/text()`。区别在于查找范围：前者全页找（未加 `[:10]` 会把 6 个分组的所有诗都取出来），后者只在当前这首诗里找，所以循环里的取值不会退化成“每首都取第一条”。

2. 找到详情Request和回调函数的代码，说明Item怎样从列表页传给详情页，以及完整Item在哪里输出。

答：列表回调里先建好 `item` 并填 name、author，再 `yield scrapy.Request(url, meta={"kk": item}, callback=self.parse_detail)`；`meta` 是随这条请求一起走的字典，响应回来时在 `parse_detail()` 里用 `response.meta["kk"]` 原样取回同一个 Item，再补 `content`。完整 Item 只在 `parse_detail()` 末尾 `yield item` 输出，列表回调不再输出 Item，保证一次运行 10 条而不是 20 条。

3. 找到正文XPath和清洗代码，解释为什么使用 `string(...)`，怎样验证没有漏掉后半首诗。

答：正文用 `response.xpath("string(//div[@class='contson'])").get()`，然后去掉 `\n` 和空格。详情页正文是 `…宫花寂寞红。<br>白头宫女在，闲坐说玄宗。`，如果只取 `text()` 往往只得到 `<br>` 前的第一句；`string()` 取节点及其所有后代的文字，两句一起返回。验证方法是拿 3 首诗（行宫、登鹳雀楼、相思）重新请求详情页，用同样的 XPath 取网页正文与 JSON 逐字比较，三首都相等，且每首都是完整两句、标点齐全。

4. 找到INSERT和提交代码，说明三个字段怎样对应SQL占位符；解释为什么重复运行仍可能重复入库，以及 `-O` 是否会清空数据库。

答：`values = (item["name"], item["author"], item["content"])` 按顺序对应 `INSERT INTO tangshi(name,author,content) VALUES(%s,%s,%s)` 的三个 `%s`，由 `execute(sql, values)` 参数化传入，不拼接字符串，避免诗句里的标点或引号破坏 SQL。重复运行会重复插入：Scrapy 的请求去重只在同一次运行内生效，MySQL 表上没有唯一约束，跨两次运行会各插一遍（本实验两轮共 20 条即为实例）；`-O` 只覆盖同名的 CSV/JSON 输出文件，对数据库没有任何影响，不会清表。因此每轮都要先记录 `before_count`、跑完一次爬虫后立刻用“入库后 − 入库前 = 10”核对。

## 问题处理与AI使用

| 实际问题或报错                                                                 | 定位证据                                                                                                  | 修改位置与原因                                                                                                                                                                                                                                                     | 重新验证结果                                                                                 |
| ----------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| 首次运行爬虫时 1 个请求返回 530，列表节点数为 0                                            | `logs/phase1_try.log` 中 `'downloader/response_status_count/530': 1`；`curl` 返回页面内容为 `error code: 1033` | 不是代码问题，是站点的 Cloudflare 隧道当时离线；未改代码，等待站点恢复后重试                                                                                                                                                                                                                | 恢复后 `curl -L` 返回 200、页面 41 KB，`scrapy crawl` 打印“列表节点数： 10”                             |
| 列表页请求出现 1 个 301                                                         | `logs/phase4.log` 中 `'downloader/response_status_count/301': 1`                                       | 站点把 `/gushiwen/ts` 自动补成 `/gushiwen/ts/`，Scrapy 默认跟随重定向，属正常跳转，无需修改                                                                                                                                                                                           | 跳转后 200，正常解析出 10 个节点                                                                   |
| 管道方法出现 `ScrapyDeprecationWarning`（open_spider/process_item 的 spider 参数） | `logs/phase4.log` 开头的 py.warnings                                                                     | Scrapy 2.19 的签名提醒，课堂环境仍可运行；保留教材写法，仅记录不影响结果                                                                                                                                                                                                                  | 入库仍成功，本轮新增 10 条，日志无 ERROR                                                              |
| Notebook 的核对单元报红：`AssertionError`，输出“本轮新增： 0”                           | 单元13 输出“入库前： 10 入库后： 10”和“入库前： 20 入库后： 20”；`data/before_count.txt` 的内容被改成了入库后的条数；表中本来就有前一轮的记录         | 不是采集或 SQL 错误。重复执行了“数据库准备”单元，`before_count` 被读成入库后的条数，而当时没有重新启动爬虫，`after - before` 当然是 0。处理分两步：①按手册“不清表凑数量、重新建立本轮前后计数”，以 10 为基准重新运行一次爬虫，`assert` 的判定标准不变；②把“数据库准备”单元改成“基准只记录一次”——`data/before_count.txt` 已存在时沿用其中的值而不覆盖，并在单元上方写清执行顺序，避免重复执行或 Run All 再次把基准移位 | 重新运行后输出“入库前： 10 入库后： 20，本轮新增： 10”，逐字段比较通过；随后又连续重复执行两次该组单元，基准仍为 10、结果仍通过。数据未删除，表中共 20 条 |

- 是否使用AI；用于哪些位置：使用了 AI 助手协助理解 `div.typecont`/`span`/`contson` 的节点关系、检查 `row.xpath()` 与 `response.xpath()` 的差异、解释 530 报错含义，以及整理报告文字；爬虫、Item、管道、Notebook 代码均在本机课程 Docker 中实际补全并运行。
- 对AI建议怎样进行网页、代码或数据核对：所有 XPath 都在真实页面源码里核对过（列表节点与正文容器片段已贴入本报告）；条数用 `len()`/`nunique()`/`item_scraped_count` 三方对照；字段用 3 首诗回访网页逐字比对；入库结果用“前后计数差值 + 数据库与 JSON 排序后逐字段比较”验证，未采用未经运行验证的建议。


