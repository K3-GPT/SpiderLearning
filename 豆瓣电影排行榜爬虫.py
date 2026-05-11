import time
import requests

# 获取用户想要抓取的页数
pages = int(input('请输入你想抓取的页数:'))

# 设置请求头，模拟浏览器访问
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/104.0.0.0 Safari/537.36"
}

# 循环抓取指定页数的数据
for i in range(pages):

    # 构建请求URL，每次请求20条数据
    # start参数控制起始位置，i*20实现分页
    url = f"https://movie.douban.com/j/chart/top_list?type=24&interval_id=100%3A90&action=&start={i*20}&limit=20"

    # 发送GET请求并获取JSON数据
    response = requests.get(url, headers=headers)
    json_data = response.json()

    # 遍历当前页的电影数据，逐条写入文件
    for json in json_data:
        with open(f'douban_movie.json', 'a', encoding='utf-8') as f:
            f.write(str(json) + ',\n')

    # 打印进度提示
    print(f'第{i+1}页数据下载成功')
    
    # 休眠3秒，避免请求过于频繁被反爬虫机制拦截
    time.sleep(3)