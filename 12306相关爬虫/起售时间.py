# 爬取12306官网的全国火车站起售时间信息，并将数据保存为Excel文件。

import time
import pandas as pd
from datetime import datetime
from _utils import new_session

_URL = "https://kyfw.12306.cn/index/otn/index12306/queryAllCacheSaleTime"


def query():
    """查询所有车站车票起售时间，返回 DataFrame"""
    sess = new_session()
    response = sess.get(url=_URL)
    time.sleep(5)  # 防封IP（不要低于3）
    data_list = pd.json_normalize(response.json()["data"], errors="ignore")
    return data_list


def main():
    """交互式入口：查询起售时间并保存为 Excel"""
    print("正在查询全国车站起售时间...")
    data_list = query()

    curr_time = datetime.now()
    timestamp = datetime.strftime(curr_time, "%Y-%m-%d %H-%M-%S")
    rows = data_list.shape
    print(f"请求得到的表格有{rows[0]}行，{rows[1]}列")

    filename = f"全国火车站起售时间-{timestamp}.xlsx"
    data_list.to_excel(filename, index=False)
    print(f"{filename}  表格保存完成！")


if __name__ == "__main__":
    main()
