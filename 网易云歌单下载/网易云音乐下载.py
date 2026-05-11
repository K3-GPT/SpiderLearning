"""
网易云音乐歌单下载器(现网易云音乐已关闭下载功能，仅支持客户端下载)

功能：下载网易云音乐指定歌单中的所有歌曲

使用前准备：
1. 确保已安装依赖：pip install requests lxml jsonpath PyExecJS
2. 确保已安装Node.js依赖：npm install crypto-js
3. 在下方配置区域填入你的网易云音乐Cookie

获取Cookie方法：
1. 浏览器打开 https://music.163.com 并登录账号
2. 按 F12 打开开发者工具
3. 切换到 Network（网络）标签页
4. 刷新页面
5. 点击任意一个请求
6. 在 Request Headers 中找到 Cookie 字段，复制完整内容
7. 粘贴到下方 COOKIE 变量中

注意：本程序仅供学习交流使用，请遵守相关法律法规和网站使用条款
"""

import os
import json
import time
import execjs
import requests
from lxml import etree
from jsonpath import jsonpath


# ==================== 配置区域 ====================

# 网易云音乐Cookie（必填，请替换为你自己的Cookie）
COOKIE = '在此粘贴你的Cookie'

# 要下载的歌单链接（可修改为任意公开歌单）
# 示例歌单：经典粤语合集
# 将自己的歌单公开后，复制url即可下载
PLAYLIST_URL = 'https://music.163.com/playlist?id=2476663154'

# 下载目录（歌曲保存位置）
DOWNLOAD_DIR = '网易云音乐'

# 请求间隔时间（秒），避免请求过快被封禁
REQUEST_INTERVAL = 1

# ==================== 配置区域结束 ====================


# 定义HTTP请求头
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36',
    'Cookie': 'COOKIE',
   
    'Referer': 'https://music.163.com/',
}


def get_music_url(music_id):
    """
    获取指定音乐ID的下载链接
    
    参数:
        music_id: 网易云音乐歌曲ID
        
    返回:
        str: 音乐下载链接，失败则返回None
    """
    # 构建API请求参数
    args_dict = {
        "ids": f"[{music_id}]",
        "level": "standard",  # 音质等级：standard=标准, higher=较高, exhigh=极高, lossless=无损, hires=Hi-Res
        "encodeType": "aac",
        "csrf_token": COOKIE.split('csrf_token=')[1].split(';')[0] if 'csrf_token=' in COOKIE else ''
    }

    # 将字典转换为JSON字符串
    args_str = json.dumps(args_dict)

    # 读取并执行JS加密脚本，生成加密参数
    js_data = open('wangyiyun.js', encoding='utf-8').read()
    js_obj = execjs.compile(js_data)
    form_data = js_obj.call('get_data', args_str)

    # 网易云音乐API接口地址
    url = 'https://music.163.com/weapi/song/enhance/player/url/v1'

    # 发送POST请求获取音乐URL
    response = requests.post(url, headers=HEADERS, data=form_data)

    # 从响应中提取音乐下载链接
    music_url_list = jsonpath(response.json(), '$..url')
    
    # 检查是否成功获取到有效的下载链接
    if not music_url_list or music_url_list[0] is None:
        print(f"警告: 音乐ID {music_id} 获取下载链接失败，可能原因：1.Cookie已过期 2.歌曲无版权 3.需要VIP")
        return None
    
    return music_url_list[0]


def get_music_content(index_url):
    """
    解析歌单页面并下载所有歌曲
    
    参数:
        index_url: 歌单页面URL
    """
    # 请求歌单页面
    response = requests.get(index_url, headers=HEADERS)
    response.encoding = 'utf-8'  # 设置响应编码

    # 将HTML文本转换为可解析的树形结构
    html = etree.HTML(response.text)

    # 使用XPath提取所有歌曲的链接（包含歌曲ID）
    id_info_list = html.xpath('//ul[@class="f-hide"]/li/a/@href')

    # 使用XPath提取所有歌曲的名称
    name_list = html.xpath('//ul[@class="f-hide"]/li/a/text()')

    # 检查是否成功提取到歌曲
    if not id_info_list:
        print("错误: 未能从歌单页面提取到歌曲信息，请检查Cookie是否有效或歌单是否存在")
        return

    print(f"共找到 {len(id_info_list)} 首歌曲\n")

    # 创建下载目录（如果不存在）
    if not os.path.exists(DOWNLOAD_DIR):
        os.mkdir(DOWNLOAD_DIR)
        print(f"已创建下载目录: {DOWNLOAD_DIR}\n")

    # 遍历下载每首歌曲
    success_count = 0
    fail_count = 0
    
    for id_info, name in zip(id_info_list, name_list):
        # 从链接中提取歌曲ID（格式: /song?id=xxx）
        music_id = id_info.split('=')[1]

        print(f"[{success_count + fail_count + 1}/{len(id_info_list)}] 正在处理: {name}")

        # 获取音乐下载链接
        music_url = get_music_url(music_id)
        
        # 如果获取失败，跳过该歌曲
        if music_url is None:
            print(f"  跳过歌曲: {name}\n")
            fail_count += 1
            continue

        # 请求音乐文件数据
        music_response = requests.get(music_url, headers=HEADERS)
        
        # 清理文件名中的非法字符
        safe_name = name.replace('/', '-').replace('?', '？').replace('"', '“').replace('<', '《').replace('>', '》').replace(':', '：').replace('*', '×').replace('\\', '、').replace('|', '丨')
        
        # 保存音乐文件
        file_path = f'./{DOWNLOAD_DIR}/{safe_name}.mp3'
        with open(file_path, 'wb') as file:
            file.write(music_response.content)

        print(f"  下载成功: {safe_name}.mp3\n")
        success_count += 1

        # 请求间隔，避免被封禁
        time.sleep(REQUEST_INTERVAL)

    # 输出下载统计
    print("\n" + "="*50)
    print(f"下载完成！成功: {success_count} 首，失败: {fail_count} 首")
    print(f"保存位置: {os.path.abspath(DOWNLOAD_DIR)}")
    print("="*50)


if __name__ == '__main__':
    # 检查Cookie是否配置
    if COOKIE == '在此粘贴你的Cookie':
        print("错误: 请先配置Cookie！")
        print("打开本文件，找到 COOKIE 变量，填入你的网易云音乐Cookie")
        print("\n获取Cookie方法：")
        print("1. 浏览器打开 https://music.163.com 并登录")
        print("2. 按F12打开开发者工具")
        print("3. 切换到Network标签，刷新页面")
        print("4. 点击任意请求，复制Request Headers中的Cookie值")
        exit(1)

    print("网易云音乐歌单下载器")
    print(f"歌单链接: {PLAYLIST_URL}")
    print("="*50 + "\n")

    # 开始下载
    get_music_content(PLAYLIST_URL)
