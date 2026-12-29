import pandas as pd
import urllib3
import math

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)


def analyse(exchange):
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\BTC\excha'
                     r'nge_strategy\short_new_coin\analyse\SNC4a_data\{}'.format(exchange))
    for index, row in df.iterrows():
        #通过条件getLs索引可条件计算月份，1开始可计算所有月份，2开始则排除第一个月
        getLs = list(row)[1:]
        mulGet = math.prod(getLs)
        addGet = sum(getLs)
        xRate = mulGet / addGet
        df.loc[index, 'mulG'] = round(mulGet, 3)
        df.loc[index, 'addG'] = round(addGet, 3)
        df.loc[index, 'xR'] = round(xRate, 3)
    df = df.sort_values(by='xR', ascending=False)
    print(df[:1000])


if __name__ == '__main__':
    analyse('bnc')
