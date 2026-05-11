# DrissionPage 库启动一个 Chrome 浏览器 下载能看到的所有ppt图片，不包括VIP图片
# 本项目只做爬虫教程，不涉及任何商业用途。请勿用于非法用途。

from DrissionPage import ChromiumPage

# 实例化谷歌浏览器
page = ChromiumPage()

# 设置窗口最大化
page.set.window.max()

# 打开对应的网页
page.get('具体的ppt的地址')
# 定义所有图片标签
image_list = page.eles('xpath=//div[@class="thumb-li"]/img')

# 定义计数变量,用于给图片命名
count = 1

# 遍历出每张图片是标签
for image in image_list:
    # 下载图片标签里的图片
    url = image.save(path='PPT图片', name=f'第{count}页.jpg', rename=False)

    print(f'第{count}页下载成功')

    # 页数+1
    count += 1

page.quit()