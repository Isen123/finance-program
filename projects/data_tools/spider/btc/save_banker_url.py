import os
import time
import pandas as pd
import urllib3
from DrissionPage import ChromiumOptions, WebPage

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
# pd.set_option('display.max_rows', 50000)


def get_one_page(url):
    while True:
        try:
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
            time.sleep(10)
            print('\n点击验证获取币表................................................'
                  '...................................................................')
            browser.actions.move_to((90, 290)).click()
            # 获取文本
            time.sleep(2)
            data = browser.html
            browser.quit()
            # 整理
            create_list = []
            data = data.split('"holdings":')[1].split(',"next"')[0]
            data = data.replace('true', '"true"')
            data = data.replace('null', '"null"')
            data = data.replace('false', '"false"')
            data = eval(data)
            # print(new_coin_1h)
            break
        except:
            time.sleep(1)
            #打印错误
            # traceback.print_exc()
            print('retry address list********************************************************************'
                  '**************************************************************************')
    for i in range(0, len(data)):
        one_coin_list = []
        # 添加地址
        address = data[i]['token']['address']
        one_coin_list.append(address)
        # 添加名字
        symbol = data[i]['token']['symbol']
        one_coin_list.append(symbol)
        # 添加总利润
        total_profit = data[i]['total_profit']
        one_coin_list.append(round(float(total_profit), 2))
        # 汇总列表
        create_list.append(one_coin_list)
    # print(create_list)
    df = pd.DataFrame(create_list)
    # print(df)
    return df


def get_all_page(banker_name):
    df_page_url = pd.read_csv(r'D:\python\financial engineer\BTC\golden_dog_stratigies\banke'
                              r'r_follow_strategy\data\page_url\{}_list_page'.format(banker_name))
    print('即将获取的全部币表地址：')
    print(df_page_url)
    df = pd.DataFrame()
    for x in range(0, len(df_page_url)):
        list_address = df_page_url.iloc[x]['address']
        print('正在获取币表地址：')
        print(list_address)
        df_one_page = get_one_page(list_address)
        df = df._append(df_one_page, ignore_index=True)
    df.rename(columns={0: 'address', 1: 'name', 2: 'profit'}, inplace=True)
    print('去重前：')
    print(df)
    df = df.drop_duplicates()
    print('去重后：')
    print(df)
    #储存
    way = (r'D:\python\financial engineer\BTC\golden_dog'
           r'_stratigies\banker_follow_strategy\data\list_data')
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{}'.format(way, banker_name), index=False, encoding='utf-8-sig')


def filter_banker(banker_name):
    df_page_url = pd.read_csv(r'D:\python\financial engineer\BTC\golden_dog_stratigies\banker_'
                              r'follow_strategy\data\list_data\{}'.format(banker_name))
    #过滤前
    print(df_page_url)
    for index, row in df_page_url.iterrows():
        if row['profit'] < 10000:
            # print(index)
            df_page_url = df_page_url.drop(index=index)
    # print(df_page_url)
    df = df_page_url
    df.reset_index(inplace=True, drop=True)
    print('{}过滤后:'.format(banker_name))
    print(df)
    # 储存
    way = (r'D:\python\financial engineer\BTC\golden_dog'
           r'_stratigies\banker_follow_strategy\data\list_data')
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{}'.format(way, banker_name), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    # xx = get_one_page(
    #     'https://gmgn.ai/api/v1/wallet_holdings/sol/BnhsbnNZfV7xi52M5PVe9spBsv4KR3Bt565sevuojrhd?limit=50&'
    #     'orderby=last_active_timestamp&direction=desc&showsmall=true&sellout=true&hide_abnormal=true')
    # print(xx)
    get_all_page('banker2')
    # filter_banker('banker1')
