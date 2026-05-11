# 用 Playwright 控制浏览器打开小红书推荐页，然后把推荐页面上的图片链接全部提取出来保存
# 仅简单框架，获取帖子的标题、作者、点赞数等结构化数据，需要进一步优化

import json
import asyncio
from crawl4ai import AsyncWebCrawler
from crawl4ai.async_configs import BrowserConfig


async def main():
    # ========== 请在此处填写你的 Cookie ==========
    # 使用方法：打开小红书网页 -> 按F12打开开发者工具 -> Network标签 -> 刷新页面 -> 点击任意请求 -> 复制 Request Headers 中的 cookie 值
    # 或者直接粘贴浏览器地址栏 javascript:document.cookie 的输出
    RAW_COOKIE = "在此粘贴你的完整 Cookie 字符串"
    # ============================================

    def parse_cookies(raw_cookie):
        cookies = []
        for item in raw_cookie.split(";"):
            item = item.strip()
            if "=" in item:
                name, value = item.split("=", 1)
                cookies.append({
                    "name": name.strip(),
                    "value": value.strip(),
                    "url": "https://www.xiaohongshu.com"
                })
        return cookies

    cookies = parse_cookies(RAW_COOKIE) if RAW_COOKIE and RAW_COOKIE != "在此粘贴你的完整 Cookie 字符串" else []

    browser_config = BrowserConfig(
        browser_type="chromium",
        chrome_channel="msedge",
        cookies=cookies
    )
    
    async with AsyncWebCrawler(config=browser_config) as crawler:

        # 定义请求的链接
        url = 'https://www.xiaohongshu.com/explore'

        # 向目标链接发起请求获取响应数据
        result = await crawler.arun(url)

        # 返回内容转换为json格式的字符串
        json_data = result.model_dump_json()
        print("获取的数据为：", json_data)

        # 保存到 JSON 文件
        with open('data.json', 'w', encoding='utf-8') as f:
            f.write(json_data)

        data_list = json.loads(json_data)
        # print(news_data)

        for i in data_list["media"]["images"]:
            print(i)


asyncio.run(main())
