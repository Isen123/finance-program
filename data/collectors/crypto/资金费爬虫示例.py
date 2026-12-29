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
    # 这个接口不鉴权也能用；要带 Cookie / device-info 自己从浏览器复制，别提交到仓库
    cookies = {}
    headers = {}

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
