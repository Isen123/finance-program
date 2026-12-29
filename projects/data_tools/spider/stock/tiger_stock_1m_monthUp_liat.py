import pandas as pd
import requests
import urllib3
import os

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def get_up_list(page, headerMessages):
    Authorization = headerMessages[0]
    headers = {
        'Host': 'hq2.skytigris.cn',
        'Content-Type': 'application/json;charset=UTF-8',
        'Accept': '*/*',
        'Accept-Encoding': 'deflate, gzip',
        'Connection': 'keep-alive',
        'User-Agent': 'TigerTradeLite-Desktop/Win',
        'Authorization': Authorization,
        # 'PermVersion': '1704792248724',
        # 'Content - Length': '0'
    }
    '''
    compare=changeRate代表用涨跌幅排序
    order=desc代表降序
    '''
    stock_url = (r'https://hq2.skytigris.cn/market/quote/ALL?compare=changeRate&page={}&order=desc'
                 r'&device=Windows&osVer=Win%2010.0&os=Windows&platform=desktop-win'
                 r'&appVer=8.27.2.0&version=8.27.2.0&deviceId=YOUR_DEVICE_ID'
                 r'&screenH=1600&screenW=2560&lang=zh_CN&vendor=itiger&channel=PC&keyform=PC'
                 r'&location=CHN&edition=full&region=CHN&license=TBNZ&appName=TigerTradeLite'
                 r'&uuid=3505197790115727'.format(page))
    # # print(stock_url)
    data = requests.get(stock_url, headers=headers, verify=False).json()
    df = data['items'][0]['new_coin_1h']
    df = pd.DataFrame(df)
    # del df['postHourTrading'], df['nameCN'], df['preHourTrading'],  df['overnightTrading']
    # print(df)
    return df


def get_all(headerMessages):
    all_stock_list = []
    i = 0
    while True:
        try:
            df = get_up_list(i, headerMessages)
            stocks = list(df['symbol'])
            all_stock_list.append(stocks)
            print(i)
            print(all_stock_list)
            i += 1
        except:
            break

    stock_df = pd.DataFrame(all_stock_list)
    print(stock_df)
    # 储存
    way = (r'C:\Users\17720\Desktop\python\financial en'
           r'gineer\AAA_database\data\stock\1min')
    try:
        os.makedirs(way)
    except:
        pass
    stock_df.to_csv(r'{}\temporary_month_spider_list'.format(way), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    '''变量区'''
    the_headerMessages = [
        'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE3MzEwMzY0NzQsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoiR1lXaEVPVzdDOEh5OUROYnhQNkl6TUlaRjVUUERoIn0.3euhl4RDzxlIpZdvfPlHv9WfY8lxoTsriIR8qPtuOEZQ1YLILXYWfCX2nOzoIEt8COxQu9Uq0K-JtY9qsXv8dw'
    ]
    # get_up_list(0,the_headerMessages)
    get_all(the_headerMessages)
