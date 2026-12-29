import pandas as pd
import requests
import os
import datetime
import urllib3
urllib3.disable_warnings()

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 300)


def spider_cp(page, headerMessages):
    UserAgent = headerMessages[0]
    Authorization = headerMessages[1]
    headers = {
        'Host': 'hq1.skytigris.cn',
        'Content-Type': 'application/json',
        'Accept': '*/*',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'X-API-Version': 'v2',
        'User-Agent': UserAgent,
        'Accept-Language': 'zh-Hans-CN;q=2, en-GB;q=0.9',
        'Authorization': Authorization
        # 'Content-Length': '2'
    }

    url = r'https://hq1.skytigris.cn/market/option/ranking?optionRank' \
          r'ingId=totalVolume&size=20&page={}' \
          r'&account_id=446812&screenW=390&channel=modfut&d' \
          r'eviceId=YOUR_ID&os=i' \
          r'OS&platform=iOS&appName=TigerTradeLite&vendor=AppStore&ed' \
          r'ition=full&lang=zh_CN&location=CHN&region=CHN&device=iPhon' \
          r'e%2013&device_model=iPhone&screenH=844'.format(page)
    data = requests.get(url, headers=headers, verify=False).json()
    print(data)
    df = data['new_coin_1h']
    df = pd.DataFrame(df)
    # print(df)
    return df


def clean(headerMessages):
    page = 1
    df = spider_cp(0, headerMessages)
    while True:
        df1 = spider_cp(page, headerMessages)
        df = df.append(df1)
        last_vol = int(df.iloc[-1]['totalVolume'])
        page += 1
        if last_vol < 50000:
            break
    df = df.reset_index(inplace=False, drop=True)
    # 排除50000以下
    for index, row in df.iterrows():
        if row['totalVolume'] < 50000:
            break
    df = df.iloc[0:index]
    # 排除ETF
    for index, row in df.iterrows():
        name = row['nameCN']
        ETF_select = name.find('ETF')
        ETN_select = name.find('ETN')
        index_select = name.find('指数')
        if ETF_select != -1 or ETN_select != -1 or index_select != -1:
            df = df.drop(index)
    df = df.reset_index(inplace=False, drop=True)
    return df


def calculate_cp(headerMessages):
    df = clean(headerMessages)
    print(df)
    # 计算日期
    t = pd.datetime.now()
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    open_time = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 21, 29)
    # 若已经开盘，则计入下一日
    if t >= open_time:
        print('已开盘，加一日')
        t = t + datetime.timedelta(days=1)
        year = int(str(t).split()[0].split('-')[0])
        month = int(str(t).split()[0].split('-')[1])
        day = int(str(t).split()[0].split('-')[2])
    # 创建文件夹
    try:
        os.makedirs(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\option_str'
                    r'ategies\company_option_cp_strategy\spider_CP_data\{}\month_{}'.format(year, month))
    except:
        pass
    df.to_csv(r'C:\Users\17720\Desktop\python\financial eng'
              r'ineer\Tiger\option_strategies\company_option_cp_strategy\spider_'
              r'CP_data\{}\month_{}\day_{}'.format(year, month, day), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    the_headerMessages = [
        'Stock/8.0.42 (iPhone; iOS 16.0; Scale/3.00) tigerbrokers',
        'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUifQ.eyJub25jZSI6IkFvVkNkeGRMc1M4NFdNaVB5OXpXRUhJNENUQ3RXeiIsImlzcyI6IkdMT0JBTCJ9.OeDym6j68KfHW5LahAR1ElKzGlvOMe-Ald8s4KODtU8rkjbwWyDrq0tWIf_uVqM9DETsD0RANGMHzqdJkRDk9g'
    ]
    calculate_cp(the_headerMessages)

    # t = pd.datetime.now()
    # calculate_option()
    # print('{} 爬取结果↑↑↑↑↑↑'.format(t))
    # while True:
    #     t = pd.datetime.now()
    #     year = int(str(t).split()[0].split('-')[0])
    #     month = int(str(t).split()[0].split('-')[2])
    #     day = int(str(t).split()[0].split('-')[2])
    #     cal_time1 = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 6, 0)
    #     cal_time2 = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 11, 0)
    #     if cal_time1 < t < cal_time2:
    #         while True:
    #             try:
    #                 calculate_cp()
    #                 break
    #             except:
    #                 print('发生错误，重试中!')
    #                 time.sleep(3)
    #                 pass
    #         print('{} 爬取结果↑↑↑↑↑↑'.format(t))
    #         print('定时作业完成，暂停2小时...')
    #         time.sleep(7200)
    #     else:
    #         print('{} waiting...'.format(t))
    #         time.sleep(600)
