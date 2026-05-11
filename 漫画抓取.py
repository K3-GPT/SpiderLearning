# 仅适用于免费漫画

import os
import re
import requests
from lxml import etree
from jsonpath import jsonpath

# 定义请求头
headers = {
    "referer": "https://www.mkzhan.com/",
    "cookie": "__login_his_sync=0; UM_distinctid=19aee5aaafa14aa-0bc1133dca48de-26061a51-168000-19aee5aaafb1255; tourist_expires=1; readMode=scroll; redirect_url=%2F212886%2F752376.html; CNZZDATA1262045698=1578156551-1764935511-%7C1764935916",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36"
}

# 定义漫画的链接
url = "https://www.mkzhan.com/216912/"
response = requests.get(url, headers=headers)
# print(response.text)

# 筛选章节ID和标题名称
html_tree = etree.HTML(response.text)
chapter_data_list = html_tree.xpath('//li/a[@class="j-chapter-link"]/@data-hreflink')
chapter_name_list = html_tree.xpath('//li/a[@class="j-chapter-link"]/text()[normalize-space()]')
# print(chapter_data_list, chapter_name_list)

# 逆序处理
chapter_data_list.reverse()
chapter_name_list.reverse()
# print(chapter_data_list, chapter_name_list)

# 遍历出每章的信息
for chapter_name, chapter_data in zip(chapter_name_list, chapter_data_list):
    # 处理章节名称中的多余字符
    chapter_name = chapter_name.replace('\n', '').replace(' ', '')
    # print(chapter_name, chapter_data)

    # 筛选出漫画ID和章节ID
    data = re.findall('/(.*?)/(.*?).html', chapter_data)[0]
    # print(data)

    print(f'================开始下载{chapter_name}================')

    # 格式化请求链接
    url = f"https://comic.mkzcdn.com/chapter/content/v1/?chapter_id={data[1]}&comic_id={data[0]}&format=1&quality=1&type=1&sign=40606c0079eb7eca9010c0b17610a179&sign=40606c0079eb7eca9010c0b17610a179&uid=80946416"
    # print(url)

    # 发起请求获取漫画图片链接的数据包
    response = requests.get(url, headers=headers)
    # print(response.json())

    # 筛选出所有的漫画图片链接
    image_url_list = jsonpath(response.json(), '$..image')

    # 创建章节文件夹
    if not os.path.exists(chapter_name):
        os.mkdir(chapter_name)

    # 定义变量作为图片序号
    count = 1

    # 遍历出每张漫画图片链接
    for image_url in image_url_list:
        # 请求每张图片链接
        response = requests.get(image_url, headers=headers)
        # 将图片数据写入到图片文件中
        with open(f'./{chapter_name}/{count}.jpg', 'wb') as file:
            file.write(response.content)
        # 提示
        print(f'第{count}页下载完毕')

        # 页数+1
        count += 1

    print(f'================{chapter_name}下载完毕================')

