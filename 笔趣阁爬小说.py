# -*- coding: utf-8 -*-
import requests
import parsel
import os
import time
from urllib.parse import urljoin

# ------------------------------- 多源配置 ----------------------------------
# 在这里管理所有书源，用户启动时可选择
SOURCES = {
    '1': {
        'name': '源A - 新笔趣阁',
        'catalog_domain': 'https://www.biquge7.xyz',   # 获取章节列表的域名
        'content_domain': 'https://www.biquge7.xyz',   # 获取章节内容的域名
        'catalog_url_template': '{domain}/{book_id}',  # 目录页URL模板
        'chapter_selector': 'div.list ul li a',        # 章节列表CSS选择器
        'content_selector': 'div.text'                 # 正文内容CSS选择器
    },
    '2': {
        'name': '源B - 33小说网',
        'catalog_domain': 'https://www.33bqg.com',
        'content_domain': 'https://www.33bqg.com',
        'catalog_url_template': '{domain}/book/{book_id}/', # 注意路径与源A不同
        'chapter_selector': 'div.chapter-list dd a',   # 33小说网的选择器，需测试
        'content_selector': 'div#chaptercontent'       # 备用选择器
    }
    # 👇 你可以按这个格式继续添加更多书源
    # '3': {
    #     'name': '源C - 示例网站',
    #     'catalog_domain': 'https://www.example.com',
    #     'content_domain': 'https://www.example.com',
    #     'catalog_url_template': '{domain}/book/{book_id}',
    #     'chapter_selector': 'div.chapter-list a',
    #     'content_selector': 'div.content',
    #     'headers': {  # 可选：为该源单独定制请求头
    #         'User-Agent': '...'
    #     }
    # }
}


# ------------------------------- 全局配置 ----------------------------------
SAVE_DIR = '小说下载\\'          # 小说保存的文件夹
REQUEST_DELAY = 3            # 请求间隔(秒)，防止请求过快
DEFAULT_HEADERS = {             # 默认请求头
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.8,zh-TW;q=0.7,zh-HK;q=0.5,en-US;q=0.3,en;q=0.2',
}


# ------------------------------- 功能函数 ----------------------------------

def create_save_directory():
    """创建保存小说文件的文件夹"""
    if not os.path.exists(SAVE_DIR):
        os.makedirs(SAVE_DIR)
        print(f"[系统] 已创建文件夹: {SAVE_DIR}")

def fetch_html(url, headers=None, timeout=10):
    """
    发送HTTP请求并获取网页文本内容
    返回: (状态码, 网页文本) 或 (None, None) 若出错
    """
    final_headers = DEFAULT_HEADERS.copy()
    if headers:
        final_headers.update(headers)

    try:
        resp = requests.get(url, headers=final_headers, timeout=timeout)
        if resp.status_code != 200:
            print(f"[错误] 请求失败，状态码: {resp.status_code}，URL: {url}")
            return None, None
        # 自动检测并设置编码，防止乱码
        resp.encoding = resp.apparent_encoding
        return resp.status_code, resp.text
    except requests.exceptions.RequestException as e:
        print(f"[网络错误] 请求 {url} 时出错: {e}")
        return None, None

def get_chapter_list(book_id, source):
    """
    根据选定的书源，获取小说的章节列表
    返回: 包含 (章节标题, 章节URL绝对路径) 的列表
    """
    # 1. 构建目录页URL
    catalog_url = source['catalog_url_template'].format(
        domain=source['catalog_domain'],
        book_id=book_id
    )
    print(f"[信息] 正在获取目录页: {catalog_url}")

    # 2. 请求目录页
    status, html = fetch_html(catalog_url, headers=source.get('headers'))
    if status != 200 or html is None:
        print("[错误] 目录页获取失败，请检查书号是否正确或网站是否可访问。")
        return []

    # 3. 解析页面，提取章节列表
    selector = parsel.Selector(html)
    chapter_items = selector.css(source['chapter_selector'])

    if not chapter_items:
        print("[错误] 未找到章节列表，请检查页面结构是否变化。")
        return []

    # 4. 提取并处理章节信息
    chapters = []
    for item in chapter_items:
        title = item.css('::text').get()
        href = item.css('::attr(href)').get()
        if title and href:
            # 拼接完整的章节URL
            full_url = urljoin(source['content_domain'], href)
            chapters.append((title.strip(), full_url))

    print(f"[成功] 共获取到 {len(chapters)} 个章节。")
    return chapters

def download_chapter(chapter_title, chapter_url, source):
    """
    下载单个章节的内容并保存为文件
    返回: (是否成功, 内容文本)
    """
    print(f"[下载中] 正在下载: {chapter_title}")

    # 1. 请求章节页面
    status, html = fetch_html(chapter_url, headers=source.get('headers'))
    if status != 200 or html is None:
        print(f"[错误] 章节 [{chapter_title}] 下载失败，URL可能失效。")
        return False, None

    # 2. 解析正文内容
    selector = parsel.Selector(html)
    content_div = selector.css(source['content_selector'])

    # 针对一些网站的特殊处理：如果默认选择器找不到，尝试备用选择器
    if not content_div and source['content_selector'] != 'div#chaptercontent':
        content_div = selector.css('#chaptercontent')

    if not content_div:
        print(f"[错误] 章节 [{chapter_title}] 内容解析失败，未找到正文。")
        return False, None

    # 提取文本，并用换行符连接
    content_lines = content_div.css('::text').getall()
    if not content_lines:
        print(f"[警告] 章节 [{chapter_title}] 正文为空。")
        return False, None

    # 清理文本：去除首尾空白，过滤空行
    clean_content = '\n'.join([line.strip() for line in content_lines if line.strip()])
    if not clean_content:
        print(f"[警告] 章节 [{chapter_title}] 正文为空（清理后）。")
        return False, None

    # 3. 保存到文件
    # 清理文件名中的非法字符
    safe_title = "".join(c for c in chapter_title if c not in r'\/:*?"<>|')
    file_path = os.path.join(SAVE_DIR, f"{safe_title}.txt")
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(clean_content)
        print(f"[完成] 已保存: {chapter_title}")
        return True, clean_content
    except IOError as e:
        print(f"[文件错误] 保存章节 [{chapter_title}] 失败: {e}")
        return False, None

def select_source():
    """
    让用户交互式地选择一个书源
    返回: 选中的书源配置字典
    """
    print("\n========== 请选择书源 ==========")
    for key, source in SOURCES.items():
        print(f"{key}. {source['name']}")

    while True:
        choice = input("\n请输入序号 (1-{}): ".format(len(SOURCES))).strip()
        if choice in SOURCES:
            return SOURCES[choice]
        else:
            print(f"[错误] 无效选择，请输入1-{len(SOURCES)}之间的数字。")

def main():
    """
    主流程：
    1. 用户选择书源
    2. 输入书号
    3. 获取章节列表
    4. 逐个下载章节
    """
    create_save_directory()

    # 选择书源
    selected_source = select_source()
    print(f"\n[信息] 当前使用: {selected_source['name']}")

    # 输入书号
    book_id = input("\n请输入小说书号（数字ID）: ").strip()
    if not book_id.isdigit():
        print("[错误] 书号必须是数字。")
        return

    # 获取章节列表
    chapters = get_chapter_list(book_id, selected_source)
    if not chapters:
        print("[错误] 未获取到章节列表，程序终止。")
        return

    # 开始下载
    print(f"\n[开始] 开始下载小说，共 {len(chapters)} 个章节...\n")
    success_count = 0
    for idx, (title, url) in enumerate(chapters, start=1):
        print(f"进度: {idx}/{len(chapters)}", end=" ")
        success, _ = download_chapter(title, url, selected_source)
        if success:
            success_count += 1
        time.sleep(REQUEST_DELAY)

    print(f"\n[全部完成] 成功下载 {success_count}/{len(chapters)} 个章节。")

if __name__ == "__main__":
    main()