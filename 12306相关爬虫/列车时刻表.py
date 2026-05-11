# 根据车次号查询全程停靠站时刻

import pandas as pd
from datetime import datetime
from _utils import new_session, lookup_train_no

_URL = "https://kyfw.12306.cn/otn/czxx/queryByTrainNo"
_REFERER = "https://kyfw.12306.cn/otn/view/onTimeOrLate.html"


def query(train_code, from_telecode, to_telecode, depart_date):
    """查询列车时刻表

    参数：
        train_code: 显示车次，如 "G1"
        from_telecode: 出发站电报码
        to_telecode: 到达站电报码
        depart_date: 出发日期，如 "2025-05-01"
    """
    sess = new_session(referer=_REFERER)
    # 通过显示车次自动查询内部车次号
    train_no = lookup_train_no(sess, train_code, from_telecode, to_telecode, depart_date)
    params = {
        "train_no": train_no,
        "from_station_telecode": from_telecode,
        "to_station_telecode": to_telecode,
        "depart_date": depart_date,
    }
    return sess.get(url=_URL, params=params).json()


def main():
    """交互式入口：查询列车时刻表"""
    from 车站查询 import query as sq, parse, name_to_code

    print("正在加载车站数据...")
    df = parse(sq())
    print(f"已加载 {len(df)} 个车站")

    train_code = input("车次（如 G1）: ").strip()
    from_name = input("出发站: ").strip()
    to_name = input("到达站: ").strip()
    depart_date = input("日期（如 2026-05-05）: ").strip()

    try:
        fc = name_to_code(from_name, df)
        tc = name_to_code(to_name, df)
    except ValueError as e:
        print(e)
        return

    print(f"\n正在查询 {depart_date} {train_code} 次列车时刻表...")
    result = query(train_code, fc, tc, depart_date)

    if result.get("status") and result.get("data"):
        data_list = pd.json_normalize(result["data"], errors="ignore")
        print(data_list.to_string(index=False))

        if input("\n是否保存为 Excel？(y/n): ").strip().lower() == "y":
            timestamp = datetime.now().strftime("%H%M%S")
            filename = f"时刻表-{train_code}-{timestamp}.xlsx"
            data_list.to_excel(filename, index=False)
            print(f"已保存 {filename}")
    else:
        print("查询失败：", result.get("messages", "未知错误"))


if __name__ == "__main__":
    main()
