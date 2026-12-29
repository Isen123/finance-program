from urllib.request import urlopen
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
pd.set_option('display.max_columns', 50)
pd.set_option('display.float_format', lambda x: '%.4f' % x)

# 公共变量
MA1=10
MA2=30

# 相关系数变量
pearson_period = 10  # 根据收盘价计算相关系数的计算周期


def sig(name):
    def data_get():
        """爬取数据"""
        url = r'https://gu.sina.cn/ft/api/jsonp.php/' \
              r'var%20_W_5_1600828059832=/GlobalService.getMink?symbol=W&type=5'
        data = urlopen(url).read().decode('utf-8')
        return data

    def data_clean():
        """数据整理"""
        data = data_get()
        data = data.split('[', maxsplit=1)[-1]
        data = data.rstrip(']);')
        df = eval(data)
        df = pd.DataFrame(df)
        df.rename(columns={'d': 'time', 'o': 'open', 'h': 'high',
                           'l': 'low', 'c': 'close', 'v': 'number'}, inplace=True)
        n=100 # 最终计算行数n
        df = df.iloc[1009-n:]
        df.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\API\Trading_Trends_of_Slope_Fitting\dfx',
                  index=False)
        df = pd.read_csv(
            r'/financial engineer/Tiger/futures_strategies/Trading_Trends_of_Slope_Fitting/dfx')
        return df

    def compute_quota_number():
        """计算指标数值"""
        df = data_clean()
        df['pearson_number'] = 0
        df['TP'] = (df['high'] + df['close'] + df['low'])/3
        df['MA{}'.format(MA1)] = df['close'].rolling(MA1).mean()
        df['MA{}'.format(MA2)] = df['close'].rolling(MA2).mean()
        # pearson计算过程########################################
        # 列出pearson周期数的tp值
        for i in range(1, pearson_period + 1):
            df['TP_s{}'.format(i)] = df['TP'].shift(i)
        # 列出pearson周期数的短ma值
        for i in range(1, pearson_period + 1):
            df['ma_s{}'.format(i)] = df['MA{}'.format(MA1)].shift(i)
        df = df.dropna(how='any')
        df.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\API\Trading_Trends_of_Slope_Fitting\dfx',
                  index=False)
        df = pd.read_csv(
            r'/financial engineer/Tiger/futures_strategies/Trading_Trends_of_Slope_Fitting/dfx')
        # 计算每一行的pearson周期数的tp值与pearson周期数的ma值的相关系数并填入dataframe中
        for i in range(0, df.shape[0]):
            a = df.loc[i]
            a = np.array(a)
            ma_group = list(a[-pearson_period:])
            TP_group = list(a[-pearson_period * 2:-pearson_period])
            pearson_result = np.corrcoef(np.vstack([ma_group, TP_group]))[0][1]
            df.loc[i, 'pearson_number'] = pearson_result
        # df = df[['time', 'open', 'high', 'low', 'close', 'number', 'TP','MA{}'.format(MA1),'MA{}'.format(MA1),
        #          'pearson_number']]
        return df

    end = compute_quota_number()
    print(end)

    # 画图区 ####################################
    df = compute_quota_number()
    df.index = range(1, len(df) + 1)
    df.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\API\Trading_Trends_of_Slope_Fitting\dfx', index=True, index_label='index')
    df = pd.read_csv(r'/financial engineer/Tiger/futures_strategies/Trading_Trends_of_Slope_Fitting/dfx')
    fig = plt.figure()
    gs = GridSpec(3, 3)
    ax1 = plt.subplot(gs[0:2, :])
    # 可选要画的内容（主框）
    plt.plot(df['index'], df['TP'], c='black')
    plt.plot(df['index'], df['MA{}'.format(MA1)], c='blue')
    plt.plot(df['index'], df['MA{}'.format(MA2)], c='red')
    # plt.plot(df['index'], df['MAxy_E'], c='red')
    plt.xticks([])
    plt.title('view', fontsize=15)

    ax2 = plt.subplot(gs[2, :])
    plt.xticks(rotation=45)
    # 可选要画的内容(副框)
    plt.plot(df['index'], df['pearson_number'], c='blue')
    # plt.plot(df['index'], df['E2'], c='red')
    plt.show()




c = sig('CBOTZW')
