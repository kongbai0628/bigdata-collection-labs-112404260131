# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class ShiciItem(scrapy.Item):
    # 三个业务字段，名字必须与 item["..."] 中的键一致
    name = scrapy.Field()
    author = scrapy.Field()
    content = scrapy.Field()
    # 沿用教材的字段声明，本实验不要求填入或导出
    url = scrapy.Field()
