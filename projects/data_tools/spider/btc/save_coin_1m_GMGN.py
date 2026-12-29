import pandas as pd
import urllib3
import os
import requests
import time
import traceback
from DrissionPage import ChromiumOptions, WebPage

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def get_one_coin_part_basic(coin_address, click_sleep, text_sleep, endT):
    url = (r'https://gmgn.ai/api/v1/token_kline/sol/{}?'
           r'resolution=1m&from=1535105500&to={}'.format(coin_address, endT))
    # 配置对象
    co = ChromiumOptions()
    # co.auto_port()
    co.set_paths(browser_path='C:\Program Files\Google\Chrome\Application\chrome.exe')
    co.set_user_agent(r'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, lik'
                      r'e Gecko) Chrome/131.0.0.0 Safari/537.36')
    co.headless(True)
    # 创建对象
    browser = WebPage('d', chromium_options=co)
    browser.get(url, retry=2)
    # 定位点击过验
    time.sleep(click_sleep)
    # print('\n点击验证获1m................................................'
    #       '...................................................................')
    browser.actions.move_to((90, 290)).click()
    # 获取文本
    time.sleep(text_sleep)
    data = browser.html
    browser.quit()
    data = data.split('"list":')[1].split('}}</pre>')[0]
    data = eval(data)
    # print(new_coin_1h)
    df = pd.DataFrame(data)
    print(df)
    return df


def get_one_coin_part(coin_address, endT):
    while True:
        try:
            df = get_one_coin_part_basic(coin_address, 0, 0, endT)
            break
        except:
            print('重新点击过验.....................................................')
            get_one_coin_part_basic(coin_address, 8, 2, endT)
    return df


def get_one_coin(coin_address):
    spider_fragment_num = -1
    df = pd.DataFrame()
    endT = 2000000000
    while True:
        spider_fragment_num += 1
        df_part = get_one_coin_part(coin_address, endT)
        endT = df_part.loc[0, 'time'][:-3]
        print(endT)
        df = df_part._append(df, ignore_index=True)
        if len(df_part) == 1:
            break
    # 整理df,将时间戳转化为时间格式
    newTimeList0 = []
    for index, row in df.iterrows():
        timeStamp = int(str(row['time'])[:10])
        # print(timeStamp)
        timeArray = time.localtime(timeStamp)
        otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
        newTimeList0.append(otherStyleTime)
    # 将时间列表融合进dataframe
    df_newTime = pd.DataFrame(newTimeList0)
    df = pd.concat([df, df_newTime], axis=1)
    del df['time']
    df.rename(columns={0: 'time'}, inplace=True)
    print(df)



if __name__ == '__main__':
    # get_one_coin_part_basic('GhdNuMLcctYtgm2xo1y9gBUCGB2aXDTorkpxhRUds65R',
    #                         0, 0, 1731837660)
    # get_one_coin_part('GhdNuMLcctYtgm2xo1y9gBUCGB2aXDTorkpxhRUds65R', 1931837660)
    get_one_coin('8ncucXv6U6epZKHPbgaEBcEK399TpHGKCquSt4RnmX4f')
