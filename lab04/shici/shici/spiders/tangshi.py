import scrapy
from shici.items import ShiciItem


class TangshiSpider(scrapy.Spider):
    name = "tangshi"
    allowed_domains = ["www.bspider.top"]
    start_urls = ["http://www.bspider.top/gushiwen/ts"]

    def parse(self, response):
        # ① 列表分组容器 div.typecont，一首诗占一个 span；本实验只处理前10首
        rows = response.xpath("//div[@class='typecont']/span")[:10]#1.1
        self.logger.info("列表节点数：%s", len(rows))
        print("列表节点数：", len(rows))

        for row in rows:#1.2
            # 每首诗都要新建一个 Item
            item = ShiciItem()

            # ② 在当前 row 内部取值，不能重新从整张 response 中取第一条
            #    a 标签内是诗名
            item["name"] = row.xpath("./a/text()").get()

            #    作者是 span 的直接文本（不在 a 里面），取出后去掉两侧括号
            author = row.xpath("./text()[normalize-space()]").get()
            if author is not None:
                author = author.replace("(", "").replace(")", "")
            item["author"] = author

            # ③ 取当前诗词的 href，按教材方式补全站点域名
            url = row.xpath("./a/@href").get()#1.3
            url = "http://www.bspider.top" + url#1.4

            # ④ 这里只输出详情 Request，不再输出缺少正文的 Item
            yield scrapy.Request(
                url,
                meta={"kk": item},#3.1
                callback=self.parse_detail,#2.1
            )

    def parse_detail(self, response):#2.2
        # ⑤ 取回这条详情请求携带的 Item，键名与发送时一致
        item = response.meta["kk"]#4.1

        # ⑥ string(...) 取得 contson 容器及其后代节点的全部文字，避免只读到 <br> 前一半
        content = response.xpath("string(//div[@class='contson'])").get()
        if content is not None:
            content = content.replace("\n", "").replace(" ", "")
            item["content"] = content

        # ⑦ 三个字段在这里合并完成，再交给 Scrapy（全流程只在这里输出一次）
        yield item
