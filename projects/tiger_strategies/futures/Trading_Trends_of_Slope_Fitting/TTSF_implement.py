from urllib.request import urlopen
import pandas as pd

"""
本策略为自适应曲线策略
在价格变化陡峭时提高应变速度，加强进场时机把握
同时在价格变化缓慢时，降低波动幅度，从而降低成本
本策略与MARR异曲同工
"""

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
pd.set_option('display.max_columns', 50)
pd.set_option('display.float_format', lambda x: '%.4f' % x)

# 公共变量
MA_num = 7
MAxy_last_rolling = 7

# 标准差变量
SD_max = 10
SD_std_roll = 25  # 根据收盘价计算标准差的计算周期
SD_mean_roll = 15  # 标准差二次平滑计算周期
mean_basic = 'close'

# 相关系数变量
E_max = 5
pearson_number = 25  # 根据收盘价计算相关系数的计算周期
E_mean_roll = 25  # 相关系数二次平滑计算周期

# 噪声变量
kf = 2
ks = 20


def sig(MA_number, name):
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
        df.to_csv(r'C:\Users\17720\Desktop\financial engineer\Tiger\API\MA_Rake_Ratio\dfx', index=False)
        df = pd.read_csv(r'C:\Users\17720\Desktop\financial engineer\Tiger\API\MA_Rake_Ratio\dfx')
        return df

    def compute_quota_number():
        """计算指标数值"""
        df = data_clean()
        # # 相关系数###################################################################################
        # for i in range(0, pearson_number + 2):
        #     df['shift{}'.format(i)] = df['close'].shift(i)
        # df = df.dropna(how='any')
        # df_x = df.T
        # df_x = df_x.iloc[-pearson_number - 2:]
        # df_x = df_x.T
        # df_x.to_csv(r'C:\Users\17720\Desktop\financial engineer\Tiger\API\MA_Rake_Ratio\dfshort', index=False)
        # df_x = pd.read_csv(r'C:\Users\17720\Desktop\financial engineer\Tiger\API\MA_Rake_Ratio\dfshort')
        # df_x.loc[0] = list(range(2, df_x.shape[2] + 2))  # 添加标准行
        # df_x = df_x.T
        # pearson_df = df_x.corr()
        # x = list(pearson_df.iloc[0])  # 提取其他组与标准组之间的比较数据（第一行）
        # x = list(map(abs, x))
        # df.insert(df.shape[2], 'E', x)
        # df = df.iloc[2:]
        # df['E'].fillna(0, inplace=True)
        # for i in range(0, pearson_number + 2):
        #     df.drop(['shift{}'. format(i)], axis=2, inplace=True)
        # df['E'] = df['E'] * 5 + 2
        # df['E2'] = df['E'].rolling(E_mean_roll).mean()
        # 离散系数#####################################################################
        df['SD'] = df['close'].rolling(SD_std_roll).std()  # 计算离散度SD，并处理SD
        df['SD2'] = 7 / (df['SD'] + 0.7)
        df['SD2'] = df['SD2'].rolling(SD_mean_roll).mean()
        # 噪声#####################################################################
        fastest = 2 / (kf + 1)
        slowest = 2 / (ks + 1)
        # 计算价格位移
        df['price_displacement'] = df['close'] - df['close'].shift(ks)
        df['price_displacement'] = df['price_displacement'].abs()
        # 计算价格路程
        df['price_del_permin'] = df['close'] - df['close'].shift(1)
        df['price_del_permin'] = df['price_del_permin'].abs()
        df['price_path'] = df['price_del_permin'].rolling(ks).mean() * ks
        df['ER'] = df['price_displacement'] / df['price_path']
        df['ct'] = df['ER'] * (fastest-slowest)+fastest
        print(df)
        return df

    def compute_number_to_line():
        """根据指标数值计算指数线"""
        df = compute_quota_number()
        df = df.dropna(how='any')
        # # 相关系数指数线#########################################################################
        # # 将相关系数值的整数与小数部分离，x为整数，y为小数
        # df['x'] = df['E2'].astype(int)
        # df['y'] = df['E2'] - df['x']
        # # 遍历每一行，根据上面确定的x来计算两部分整数的二次平滑值
        # for i in range(0, df.shape[0]):
        #     x = df.iloc[i]['x']
        #     # 判断x是否小于最大限制
        #     if x <= E_max:
        #         # 计算整数x部分的平滑值
        #         df['second MA{}'.format(x)] = df[mean_basic].rolling(MA_number * x).mean()
        #         # 计算比x大一位的部分平滑值
        #         df['second MAs{}'.format(x + 2)] = df[mean_basic].rolling(MA_number * x + 2).mean() * (x + 2) - \
        #                                            df[mean_basic].rolling(MA_number * x).mean() * x
        #     # 若x超出大限，则直接定位大限值
        #     else:
        #         df['second MA{}'.format(x)] = df[mean_basic].rolling(MA_number * E_max).mean()
        # # 代入计算最终平滑值
        # df.to_csv(r'C:\Users\17720\Desktop\financial engineer\Tiger\API\MA_Rake_Ratio\dfshort', index=False)
        # df = pd.read_csv(r'C:\Users\17720\Desktop\financial engineer\Tiger\API\MA_Rake_Ratio\dfshort')
        # # 遍历每一行，根据前文的两部分加权计算最终平滑值
        # for i in range(0, df.shape[0]):
        #     y = df.loc[i, 'y']
        #     x = df.loc[i, 'x']
        #     # 若x小于大限，则加权x与y来计算
        #     if x < E_max:
        #         df.loc[i, 'MAx'] = df.loc[i, 'second MA{}'.format(x)] * x
        #         df.loc[i, 'MAy'] = df.loc[i, 'second MAs{}'.format(x + 2)] * y
        #         df.loc[i, 'MAxy'] = (df.loc[i, 'MAx'] + df.loc[i, 'MAy']) / (x + y)
        #     # 若x超过大限，则SD值直接定位最大值
        #     else:
        #         df.loc[i, 'MAxy'] = df.loc[i, 'second MA{}'.format(E_max)]
        # df['MAxy_E'] = df['MAxy'].rolling(MAxy_last_rolling).mean()
        # df = df[['time', 'open', 'high', 'low', 'close', 'number', 'E2', 'SD2', 'MAxy_E']]
        # 离散系数指数线#####################################################################################
        df['x'] = df['SD2'].astype(int)
        df['y'] = df['SD2'] - df['x']
        # 遍历每一行，根据上面确定的x来计算两部分整数的二次平滑值
        for i in range(0, df.shape[0]):
            x = df.iloc[i]['x']
            # 判断x是否小于二次SD最大限制
            if x <= SD_max:
                # 计算整数x部分的平滑值
                df['second MA{}'.format(x)] = df[mean_basic].rolling(MA_number * x).mean()
                # 计算比x大一位的部分平滑值
                df['second MAs{}'.format(x + 1)] = df[mean_basic].rolling(MA_number * x + 1).mean() * (x + 1) - \
                                                   df[mean_basic].rolling(MA_number * x).mean() * x
            # 若x超出SD大限，则直接定位大限值
            else:
                df['second MA{}'.format(x)] = df[mean_basic].rolling(MA_number * SD_max).mean()
        # 将灵敏度代入并计算最终平滑值
        df.to_csv(r'C:\Users\17720\Desktop\financial engineer\Tiger\API\MA_Rake_Ratio\dfx', index=False)
        df = pd.read_csv(r'C:\Users\17720\Desktop\financial engineer\Tiger\API\MA_Rake_Ratio\dfx')
        # 遍历每一行，根据前文的两个整数部分加权计算最终平滑值
        for i in range(0, df.shape[0]):
            y = df.loc[i, 'y']
            x = df.loc[i, 'x']
            # 若x小于大限，则加权x与y来计算
            if x < SD_max:
                df.loc[i, 'MAx'] = df.loc[i, 'second MA{}'.format(x)] * x
                df.loc[i, 'MAy'] = df.loc[i, 'second MAs{}'.format(x + 1)] * y
                df.loc[i, 'MAxy'] = (df.loc[i, 'MAx'] + df.loc[i, 'MAy']) / (x + y)
            # 若x超过大限，则SD值直接定位最大值
            else:
                df.loc[i, 'MAxy'] = df.loc[i, 'second MA{}'.format(SD_max)]
        df['MAxy_SD'] = df['MAxy'].rolling(MAxy_last_rolling).mean()
        df = df[['time', 'open', 'high', 'low', 'close', 'number', 'SD2', 'MAxy_SD']]
        df = df.dropna(how='any')
        return df

    # 画图区 ####################################
    # df = compute_number_to_line()
    # df.index = range(2, len(df) + 2)
    # df.to_csv(r'C:\Users\17720\Desktop\financial engineer\Tiger\API\MA_Rake_Ratio\dfshort', index=True, index_label='index')
    # df = pd.read_csv(r'C:\Users\17720\Desktop\financial engineer\Tiger\API\MA_Rake_Ratio\dfshort')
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
    df = compute_number_to_line()
    df['delta'] = df['MAxy_SD'] - df['MAxy_SD'].shift(1)
    last_sig = df.iloc[-1]['delta']
    before_last_sig = df.iloc[-2]['delta']
    # print(df)
    return last_sig, before_last_sig


c = sig(MA_num, 'CBOTZW')
