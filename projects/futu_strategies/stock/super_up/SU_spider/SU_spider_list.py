import pandas as pd
import requests
import urllib3
import datetime
import os


urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def get_up_list(headerMessages):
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
    stock_url = (r'https://hq2.skytigris.cn/market/quote/ALL?compare=changeRate&order=desc'
                 r'&device=Windows&osVer=Win%2010.0&os=Windows&platform=desktop-win'
                 r'&appVer=8.27.2.0&version=8.27.2.0&deviceId=YOUR_DEVICE_ID'
                 r'&screenH=1600&screenW=2560&lang=zh_CN&vendor=itiger&channel=PC&keyform=PC'
                 r'&location=CHN&edition=full&region=CHN&license=TBNZ&appName=TigerTradeLite'
                 r'&uuid=3505197790115727')
    # # print(stock_url)
    data = requests.get(stock_url, headers=headers, verify=False).json()
    # print(new_coin_1h)
    df = data['items'][0]['new_coin_1h']
    # print(df)
    df = pd.DataFrame(df)
    # print(df)
    del df['postHourTrading'], df['nameCN'], df['preHourTrading'],  df['overnightTrading']
    print(df)

    # 计算日期
    t = datetime.datetime.now()
    print('更新时间：{}'.format(t))
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    open_time = datetime.datetime(int('{}'.format(year)), int('{}'.format(month)),
                                  int('{}'.format(day)), 21, 30)
    # 若未开盘，则计入昨日
    if t <= open_time:
        t = t + datetime.timedelta(days=-1)
        print('{}号减一日'.format(day))
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    # print(year, month, day)
    # 创建文件夹
    try:
        os.makedirs(r'C:\Users\17720\Desktop\python\financial engineer\Futu\stock_'
                    r'strategies\super_up\SU_data\change_rate_list\year_{}\month_{}'.format(year,month))
    except:
        pass
    df.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\stock_strategies\super_up\SU_data\change_rate'
              r'_list\year_{}\month_{}\day_{}'.format(year, month, day), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    '''变量区'''
    the_headerMessages = [
        'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE3MjI1NjQ2NDgsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoiWVY4MmVyM3d3aTVuSjdTYjVJbmEzWWtUbWFncjhNIn0.EtmrTLCZqyWMzR0iefc_nwwAOXuFcMA7-juwfNmthVT-7SgP20czkCvUHena4Z1Z3-J85RslEZb2AAvx7u1GYg'
    ]
    get_up_list(the_headerMessages)
