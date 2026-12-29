from urllib.request import urlopen
import pandas as pd

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 30)

"""
本程序爬取股票结果为不复权！
"""


def get_singleStock_dayKline(stock, start_time='20220801', end_time='20300101'):
    # now_day = str(pd.datetime.now()).split()[0]
    # now_day='2019-10-26'
    tryNum = 105
    print("正在爬取{}日k线...".format(stock))
    while True:
        try:
            url = r'http://75.push2his.eastmoney.com/api/qt/stock/klin' \
                  r'e/get?secid={}.{}&field' \
                  r's1=f1,f2,f3,f4,f5&field' \
                  r's2=f51,f52,f53,f54,f5' \
                  r'5,f56,f57&klt=101&fqt=0&beg={}&end={}&ut=fa5fd19' \
                  r'43c7b386f172d6893dbfba10b&cb=cb65867134149286'.format(tryNum, stock, start_time, end_time)

            data = urlopen(url).read().decode('utf-8')
            data = data.split(':', maxsplit=20)[-1]
            data = data.rstrip('}});')
            # print(new_coin_1h)
            df = eval(data)
            break
        except:
            tryNum += 1
            pass

    m = ['f1', 'f2', 'f3', 'f4', 'f5']
    da = []
    for stock in df:
        da.append(dict(zip(m, stock.split(','))))
    df = pd.DataFrame(da)
    df.rename(columns={'f1': 'time', 'f2': 'open', 'f3': 'close',
                       'f4': 'high', 'f5': 'low'}, inplace=True)
    df.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\dfx', index=False)
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\dfx')
    # df['yest_close'] = df['close'].shift(2)
    # df['ratio'] = -(df['close'] - df['yest_close']) / (10 * df['yest_close']) + 2
    return df


if __name__ == '__main__':
    df = get_singleStock_dayKline('SPY')
    print(df)
