# 12306 API 通用会话工具

import requests

DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36",
}

_TICKET_QUERY_URL = "https://kyfw.12306.cn/otn/leftTicket/query"


def new_session(referer=None):
    """创建并初始化一个 12306 请求会话

    对于余票/时刻表等查询接口，12306 要求先访问首页获取 cookies。
    传入 referer URL 即可自动完成初始化。
    """
    sess = requests.Session()
    sess.headers.update(DEFAULT_HEADERS)

    if referer:
        sess.get(referer)
        sess.headers.update({"Referer": referer})

    return sess


def lookup_train_no(sess, train_code, from_telecode, to_telecode, date):
    """通过显示车次（如 G1）查询内部车次号（如 24000000G10L）

    调用余票查询接口，从返回结果中提取匹配的内部车次号。
    """
    # 确保 session 有 leftTicket/query 所需的 cookie
    sess.get("https://kyfw.12306.cn/otn/leftTicket/init")
    params = {
        "leftTicketDTO.train_date": date,
        "leftTicketDTO.from_station": from_telecode,
        "leftTicketDTO.to_station": to_telecode,
        "purpose_codes": "ADULT",
    }
    r = sess.get(_TICKET_QUERY_URL, params=params).json()
    for rec in r.get("data", {}).get("result", []):
        fields = rec.split("|")
        if len(fields) > 3 and fields[3] == train_code:
            return fields[2]
    raise ValueError(f"未找到车次 {train_code}，请检查日期和车站是否正确")
