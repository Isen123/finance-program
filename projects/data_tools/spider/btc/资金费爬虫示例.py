import re
import time
import requests
import pandas as pd
import urllib3
from scrapy import Selector
from loguru import logger

urllib3.disable_warnings()

def get_content():
    num = 0
    list2 = []
    cookies = {
        # 'theme': 'dark',
        # 'sajssdk_2015_cross_new_user': '1',
        # 'OptanonAlertBoxClosed': '2025-07-08T07:49:34.837Z',
        # '_gid': 'GA1.2.1568224332.1751960975',
        # 'sensorsdata2015jssdkcross': '%7B%22distinct_id%22%3A%22197e902c60ad81-0effa619fc7d048-26011151-1327104-197e902c60b16e5%22%2C%22first_id%22%3A%22%22%2C%22props%22%3A%7B%22%24latest_traffic_source_type%22%3A%22%E7%9B%B4%E6%8E%A5%E6%B5%81%E9%87%8F%22%2C%22%24latest_search_keyword%22%3A%22%E6%9C%AA%E5%8F%96%E5%88%B0%E5%80%BC_%E7%9B%B4%E6%8E%A5%E6%89%93%E5%BC%80%22%2C%22%24latest_referrer%22%3A%22%22%7D%2C%22identities%22%3A%22eyIkaWRlbnRpdHlfY29va2llX2lkIjoiMTk3ZTkwMmM2MGFkODEtMGVmZmE2MTlmYzdkMDQ4LTI2MDExMTUxLTEzMjcxMDQtMTk3ZTkwMmM2MGIxNmU1In0%3D%22%2C%22history_login_id%22%3A%7B%22name%22%3A%22%22%2C%22value%22%3A%22%22%7D%2C%22%24device_id%22%3A%22197e902c60ad81-0effa619fc7d048-26011151-1327104-197e902c60b16e5%22%7D',
        # 'neo-theme': 'dark',
        # '_gat_UA-162512367-1': '1',
        # '_ga': 'GA1.1.120507322.1751960975',
        # '_ga_3WP50LGEEC': 'GS2.1.s1751960977$o1$g1$t1751962129$j60$l0$h0',
    }

    headers = {
        # 'accept': '*/*',
        # 'accept-language': 'zh-CN,zh;q=0.9',
        # 'clienttype': 'web',
        # 'content-type': 'application/json',
        # 'device-info': 'eyJzY3JlZW5fcmVzb2x1dGlvbiI6Ijg2NCwxNTM2IiwiYXZhaWxhYmxlX3NjcmVlbl9yZXNvbHV0aW9uIjoiODE2LDE1MzYiLCJzeXN0ZW1fdmVyc2lvbiI6IldpbmRvd3MgMTAiLCJicmFuZF9tb2RlbCI6InVua25vd24iLCJzeXN0ZW1fbGFuZyI6InpoLUNOIiwidGltZXpvbmUiOiJHTVQrMDg6MDAiLCJ0aW1lem9uZU9mZnNldCI6LTQ4MCwidXNlcl9hZ2VudCI6Ik1vemlsbGEvNS4wIChXaW5kb3dzIE5UIDEwLjA7IFdpbjY0OyB4NjQpIEFwcGxlV2ViS2l0LzUzNy4zNiAoS0hUTUwsIGxpa2UgR2Vja28pIENocm9tZS8xMzguMC4wLjAgU2FmYXJpLzUzNy4zNiIsImxpc3RfcGx1Z2luIjoiUERGIFZpZXdlcixDaHJvbWUgUERGIFZpZXdlcixDaHJvbWl1bSBQREYgVmlld2VyLE1pY3Jvc29mdCBFZGdlIFBERiBWaWV3ZXIsV2ViS2l0IGJ1aWx0LWluIFBERiIsImNhbnZhc19jb2RlIjoiYzNlYjRmNGQiLCJ3ZWJnbF92ZW5kb3IiOiJHb29nbGUgSW5jLiAoSW50ZWwpIiwid2ViZ2xfcmVuZGVyZXIiOiJBTkdMRSAoSW50ZWwsIEludGVsKFIpIElyaXMoUikgWGUgR3JhcGhpY3MgKDB4MDAwMDQ2QTYpIERpcmVjdDNEMTEgdnNfNV8wIHBzXzVfMCwgRDNEMTEpIiwiYXVkaW8iOiIxMjQuMDQzNDc1Mjc1MTYwNzQiLCJwbGF0Zm9ybSI6IldpbjMyIiwid2ViX3RpbWV6b25lIjoiQXNpYS9TaGFuZ2hhaSIsImRldmljZV9uYW1lIjoiQ2hyb21lIFYxMzguMC4wLjAgKFdpbmRvd3MpIiwiZmluZ2VycHJpbnQiOiJhMjdkMTk4NDZkOGRjZWYxZmZhOTU2NDgwYjM0MTUzMCIsImRldmljZV9pZCI6IiIsInJlbGF0ZWRfZGV2aWNlX2lkcyI6IiJ9',
        # 'lang': 'zh-CN',
        # 'origin': 'https://www.binance.com',
        # 'priority': 'u=1, i',
        # 'referer': 'https://www.binance.com/zh-CN/futures/funding-history/perpetual/funding-fee-history',
        # 'sec-ch-ua': '"Not)A;Brand";v="8", "Chromium";v="138", "Google Chrome";v="138"',
        # 'sec-ch-ua-mobile': '?0',
        # 'sec-ch-ua-platform': '"Windows"',
        # 'sec-fetch-dest': 'empty',
        # 'sec-fetch-mode': 'cors',
        # 'sec-fetch-site': 'same-origin',
        # 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
        # 'x-passthrough-token': '',
    }

    for i in range(320,322):
        json_data = {
            'symbol': 'BTCUSDT',
            'page': i,
            'rows': 20,
        }

        while True:
            try:
                response = requests.post(
                    'https://www.binance.com/bapi/futures/v1/public/future/common/get-funding-rate-history',
                    # headers=headers,
                    json=json_data,
                    verify=False,
                )
                if response.status_code == 404:
                    break
                if response.status_code == 200:
                    break

                else:
                    print(f"错误码：{response.status_code}")
            except Exception as e:
                print(f"程序报错2：{e}")

        res  = response.json()

        # for a in res['data']:
        #     list2.append(a)
        #     num += 1
        #     logger.info(f"爬取{num}条成功")
        #     time.sleep(0.1)


    df = pd.DataFrame(list2)
    print(df)

    # df.to_excel(fr"E:\zx_爬虫逆向\aaa临时文件夹\binance.xlsx", index=False)

    logger.info("爬取完成，等待1秒程序自动退出")

    time.sleep(1)


if __name__ == '__main__':
    get_content()