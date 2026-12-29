import pandas as pd
import urllib3
from urllib.request import urlopen

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def get_stock_day_tencent(stock):
    try:
        url = (r'https://push2his.eastmoney.com/api/qt/stock/kline/get?fields1=f1,f2,f3,f4,f5,f6,f7,f8,f9,f'
               r'10,f11,f12,f13&fields2=f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61&'
               r'beg=0&end=20500101&ut=YOUR_UT&rtntype=6&'
               r'secid=0.{}&klt=101&fqt=1&cb=jsonp2953546200701'.format(stock))
        data = urlopen(url).read().decode('utf-8')
        cn_name = data.split('"name":"')[1].split('","')[0]
    except:
        url = (r'https://push2his.eastmoney.com/api/qt/stock/kline/get?fields1=f1,f2,f3,f4,f5,f6,f7,f8,f9,f'
               r'10,f11,f12,f13&fields2=f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61&'
               r'beg=0&end=20500101&ut=YOUR_UT&rtntype=6&'
               r'secid=1.{}&klt=101&fqt=1&cb=jsonp3079776600000'.format(stock))
        data = urlopen(url).read().decode('utf-8')
        cn_name = data.split('"name":"')[1].split('","')[0]
    # print(cn_name)
    data = data.split('klines":')[1].split('}});')[0]
    # print(new_coin_1h)
    data = eval(data)
    new_data = []
    for st_data_list in data:
        st_data_list = st_data_list.split(',')
        new_data.append(st_data_list)
        # print(new_data)
    df = pd.DataFrame(new_data)
    df.rename(columns={0: 'time', 1: 'open', 2: 'close', 3: 'high', 4: 'low', 5: 'volume',
                       6: 'sum'
                       }, inplace=True)
    del df[7], df[8], df[9], df[10]
    # print(df)
    return df, cn_name


if __name__ == '__main__':
    '''变量区'''
    get_stock_day_tencent('300024')
