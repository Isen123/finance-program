from urllib.request import urlopen
import pandas as pd


pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
pd.set_option('display.max_columns', 50)
pd.set_option('display.float_format', lambda x: '%.4f' % x)

# 公共变量
strategy_name='Magic_nine'


def sig():
    def data_get():
        """爬取数据"""
        url = r'https://gu.sina.cn/ft/api/jsonp.php/' \
              r'var%20_W_5_1600828059832=/GlobalService.getMink?symbol=W&type=2'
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
        df = df.iloc[600:]
        df.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\API\{}\dfx'.format(strategy_name), index=False)
        df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\API\{}\dfx'.format(strategy_name))
        return dfv


    df=data_clean()
    condition1 = df['close'] > df['close'].shift(4)
    df.loc[condition1, 'up signal'] = 'up'
    condition1 = df['close'] < df['close'].shift(4)
    df.loc[condition1, 'down signal'] = 'down'
    print(df)

    # 画图区 ####################################
    # df = compute_number_to_line()
    # df.index = range(2, len(df) + 2)
    # df.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\API\{}\dfshort'.format(strategy_name), index=True, index_label='index')
    # df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\API\{}\dfshort'.format(strategy_name))
    # fig = plt.figure()
    # gs = GridSpec(3, 3)
    # ax1 = plt.subplot(gs[0:2, :])
    # # 可选要画的内容（主框）
    # plt.plot(df['index'], df['close'], c='black')
    # plt.plot(df['index'], df['MAxy_SD'], c='blue')
    # # plt.plot(df['index'], df['MAxy_E'], c='red')
    # plt.xticks([])
    # plt.title('MA number = {},  MAxy last rolling = {}'.format(MA_num,MAxy_last_rolling), fontsize=15)
    #
    # ax2 = plt.subplot(gs[2, :])
    # plt.xticks(rotation=45)
    # # 可选要画的内容(副框)
    # plt.plot(df['index'], df['SD2'], c='blue')
    # # plt.plot(df['index'], df['E2'], c='red')
    # plt.show()

    # 最终输出



c = sig()

