# 获取全国车站名称和代码对照表

import re
import pandas as pd
from datetime import datetime
from _utils import new_session

_URL = "https://kyfw.12306.cn/otn/resources/js/framework/station_name.js"


def query():
    """获取 station_name.js 原始文本"""
    sess = new_session()
    response = sess.get(url=_URL)
    response.encoding = "utf-8"
    return response.text


def parse(js_text):
    """解析 station_name.js，返回包含车站信息的 DataFrame

    数据格式：@缩写|中文名|电报码|拼音|简拼|
    """
    match = re.search(r"var station_names\s*=\s*'([^']+)'", js_text)
    if not match:
        raise ValueError("无法解析车站数据")

    records = []
    for item in match.group(1).split("@"):
        if not item:
            continue
        parts = item.split("|")
        if len(parts) >= 5:
            records.append(
                {
                    "缩写": parts[0],
                    "中文名": parts[1],
                    "电报码": parts[2],
                    "拼音": parts[3],
                    "简拼": parts[4],
                }
            )
    return pd.DataFrame(records)


def name_to_code(name, df=None):
    """将车站中文名转换为电报码（查询余票等接口需要）"""
    if df is None:
        df = parse(query())
    match = df[df["中文名"] == name]
    if match.empty:
        raise ValueError(f"未找到车站：{name}")
    return match.iloc[0]["电报码"]


def main():
    """交互式入口：获取车站数据并可选保存为 Excel"""
    print("正在获取全国车站数据...")
    js_text = query()
    df = parse(js_text)
    print(f"获取到 {len(df)} 个车站信息")
    print(df.head(20).to_string(index=False))

    if input("\n是否保存为 Excel 文件？(y/n): ").strip().lower() == "y":
        timestamp = datetime.now().strftime("%Y-%m-%d %H-%M-%S")
        filename = f"全国车站对照表-{timestamp}.xlsx"
        df.to_excel(filename, index=False)
        print(f"已保存为 {filename}")


if __name__ == "__main__":
    main()
