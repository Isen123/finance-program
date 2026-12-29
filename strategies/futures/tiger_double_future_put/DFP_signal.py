from urllib.request import urlopen
import pandas as pd

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
now_day = str(pd.datetime.now()).split()[0]


def get_spy():
    url = r'https://push2his.eastmoney.com/api/qt/stock/kline/get?secid=107.SPY' \
          r'&fields1=f1%2Cf2%2Cf3%2Cf4%2Cf5&fields2=f51%2Cf52%2Cf53%2Cf54%2Cf55%2Cf56%2Cf57' \
          r'&lmt=3&klt=101&fqt=2&end=30000101' \
          r'&ut=YOUR_UT' \
          r'&cb=cb_1614503003643_33530116&cb_1614503003643_33530116=cb_1614503003643_33530116'
    data = urlopen(url).read().decode('utf-8')
    data = data.split(':', maxsplit=20)[-1]
    data = data.rstrip('}});')
    df = eval(data)
    m = ['f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7', 'f8']
    da = []
    for stock in df:
        da.append(dict(zip(m, stock.split(','))))
    df = pd.DataFrame(da)
    df.rename(columns={'f1': 'time', 'f2': 'open', 'f3': 'close',
                       'f4': 'high', 'f5': 'low', 'f6': 'number'}, inplace=True)
    df = df[['time', 'open', 'high', 'low', 'close', 'number']]
    open = df.iloc[-1]['open']
    print(df)
    print(open)
    return open

def get_UVXY():
    url = r'https://push2his.eastmoney.com/api/qt/stock/kline/get?secid=107.UVXY' \
          r'&fields1=f1%2Cf2%2Cf3%2Cf4%2Cf5&fields2=f51%2Cf52%2Cf53%2Cf54%2Cf55%2Cf56%2Cf57' \
          r'&lmt=3&klt=101&fqt=2&end=30000101' \
          r'&ut=YOUR_UT' \
          r'&cb=cb_1614503003643_33530116&cb_1614503003643_33530116=cb_1614503003643_33530116'
    data = urlopen(url).read().decode('utf-8')
    data = data.split(':', maxsplit=20)[-1]
    data = data.rstrip('}});')
    df = eval(data)
    m = ['f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7', 'f8']
    da = []
    for stock in df:
        da.append(dict(zip(m, stock.split(','))))
    df = pd.DataFrame(da)
    df.rename(columns={'f1': 'time', 'f2': 'open', 'f3': 'close',
                       'f4': 'high', 'f5': 'low', 'f6': 'number'}, inplace=True)
    df = df[['time', 'open', 'high', 'low', 'close', 'number']]
    open = df.iloc[-1]['open']
    print(df)
    print(open)
    return open

get_UVXY()