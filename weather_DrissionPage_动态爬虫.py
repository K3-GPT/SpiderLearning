import csv      # 写入csv文件
import time     # 导入时间模块
import os       # 文件操作
from datetime import datetime
from DrissionPage import ChromiumPage   # 自动化工具
from DrissionPage import ChromiumOptions    # 自动化工具操作对象

# ==================== 配置区域 ====================
# 起始日期（可调整）
START_YEAR = 2014
START_MONTH = 7
START_DAY = 1

# 结束日期（None表示到现在）
END_YEAR = 2016
END_MONTH = 12
END_DAY = 31

CSV_FILE = "weather.csv"
# ==================================================


def init_browser():
    """初始化浏览器对象"""
    options = ChromiumOptions()
    options.headless()
    options.set_local_port(9333)
    options.set_user_data_path('./browser_data')
    page = ChromiumPage(options)
    page.set.window.max()
    return page


def get_weather(page, date):
    print(f'正在抓取 {date} 的天气数据...')
    print(f'  正在访问网页...')
    page.get(f'https://lishi.tianqi.com/chengdu/{date}.html')

    # 等待页面加载
    time.sleep(2)

    # 尝试点击查看更多按钮（如果存在）
    more_btn = page.ele('xpath=//div[@class="lishidesc2"]', timeout=3)
    if more_btn:
        print(f'  正在加载更多内容...')
        more_btn.click()
        time.sleep(1)
    else:
        print(f'  未找到"查看更多"按钮，直接抓取数据...')

    # 筛选当月所有的天气标签
    weather_list = page.eles('xpath=//ul[@class="thrui"]/li')
    print(f'  共找到 {len(weather_list)} 条数据')

    # 定义空列表，用来存放每月的天气数据
    weather_data = []

    # 遍历出当月每天的天气标签
    for weather_info in weather_list:
        # 定义每天的天气数据字典
        day_weather_info = {
            # 筛选出当天天气标签中的时间、最高气温、最低气温、天气详情
            'date_time': weather_info.ele('xpath=./div[1]').text.split(' ')[0],
            'high': weather_info.ele('xpath=./div[2]').text.replace('℃', ''),
            'low': weather_info.ele('xpath=./div[3]').text.replace('℃', ''),
            'weather': weather_info.ele('xpath=./div[4]').text
        }
        # 再将每天的数据字典放入每月数据列表中
        weather_data.append(day_weather_info)

    print(f'{date} 天气抓取完毕，共 {len(weather_data)} 天数据\n')

    # 返回每个月的天气数据列表
    return weather_data


def init_csv():
    """初始化CSV文件，写入表头"""
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["日期", "最高气温", "最低气温", '天气'])
        print(f'已创建新的CSV文件: {CSV_FILE}')
    else:
        print(f'CSV文件已存在，将追加数据')


def append_csv(weather_data):
    """追加写入单月数据到CSV"""
    with open(CSV_FILE, "a", newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        for day_weather_dict in weather_data:
            writer.writerow(list(day_weather_dict.values()))
    print(f'  已将 {len(weather_data)} 条数据追加到CSV')


def get_all_weather():
    """获取指定日期范围的所有天气数据"""
    now = datetime.now()
    
    start_year = START_YEAR
    start_month = START_MONTH
    start_day = START_DAY
    
    end_year = END_YEAR if END_YEAR else now.year
    end_month = END_MONTH if END_MONTH else now.month
    end_day = END_DAY if END_DAY else now.day
    
    print(f'爬取日期范围: {start_year}-{start_month:02d}-{start_day:02d} 至 {end_year}-{end_month:02d}-{end_day:02d}')
    
    # 初始化CSV文件
    init_csv()
    
    # 初始化浏览器（复用）
    page = init_browser()
    
    total_months = 0
    
    try:
        # 遍历年份
        for year in range(start_year, end_year + 1):
            # 确定该年需要抓取的月份范围
            if year == start_year:
                month_start = start_month
            else:
                month_start = 1
                
            if year == end_year:
                month_end = end_month
            else:
                month_end = 12

            for month in range(month_start, month_end + 1):
                weather_time = f'{year}{month:02}'

                try:
                    # 爬虫获取这个月的天气信息
                    weather = get_weather(page, weather_time)
                    
                    # 立即写入CSV
                    if weather:
                        append_csv(weather)
                        total_months += 1
                    
                    # 添加延迟，避免请求过快被封
                    time.sleep(2)
                except Exception as e:
                    print(f'  抓取 {weather_time} 数据失败: {e}')
                    continue
    finally:
        # 关闭浏览器释放资源
        page.quit()

    print(f'\n全部天气抓取完毕，共 {total_months} 个月数据已保存到 {CSV_FILE}')


if __name__ == '__main__':
    get_all_weather()
