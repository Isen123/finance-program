import pandas as pd
import os

# import datetime

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 500)


def calculate_time_length(df, ratio):
    # 计算收益首次首超X%的持续时间
    dfX = pd.DataFrame()
    startTimeX = df.shape[0]
    for index, row in df.iterrows():
        if row['zipX'] >= ratio:
            startTimeX = index
            dfX = df[index:]
            break
    tX = 0
    for index, row in dfX.iterrows():
        if row['zipX'] >= ratio:
            tX += 1
        else:
            break
    endTimeX = startTimeX + tX - 1
    return tX, startTimeX, endTimeX


def get_time_length(filenames, dirpath):
    for filename in filenames:
        dataPath = os.path.join(dirpath, filename)
        df = pd.read_csv(dataPath)
        # A组和B组孰高，整合为最大收益组zipX
        for index, row in df.iterrows():
            if row['zipA'] >= row['zipB']:
                df.loc[index, 'zipX'] = row['zipA']
            else:
                df.loc[index, 'zipX'] = row['zipB']
        # 计算当日该交易对的最大收益
        maxRatio = round(df['zipX'].max(), 3)
        print('\n交易法：{}'.format(filename))
        print('最高收益率：{}%'.format(maxRatio))
        # 计算收益首次首超10%的持续时间
        t10, startTime10, endTime10 = calculate_time_length(df, 10)
        if t10 == 0:
            pass
        else:
            print('收益率超10%持续{}min ({}---{})'.
                  format(t10, df.loc[startTime10, 'time'], df.loc[endTime10, 'time']))
            pass
        # 计算收益首次首超15%的持续时间
        t15, startTime15, endTime15 = calculate_time_length(df, 15)
        if t15 == 0:
            pass
        else:
            print('收益率超15%持续{}min ({}---{})'.
                  format(t15, df.loc[startTime15, 'time'], df.loc[endTime15, 'time']))
            pass
        # 计算收益首次首超20%的持续时间
        t20, startTime20, endTime20 = calculate_time_length(df, 20)
        if t20 == 0:
            pass
        else:
            print('收益率超20%持续{}min ({}---{})'.
                  format(t20, df.loc[startTime20, 'time'], df.loc[endTime20, 'time']))
            pass
        '''汇总计算'''
        PN = filename[16:18]
        buyDay = filename[12:15]
        if PN == 'p2' and buyDay == 'tod':
            p2t_high = maxRatio
            p2t_t10 = t10
            p2t_t15 = t15
            p2t_t20 = t20
            endRatioT = (df.iloc[-1]['zipA'] + df.iloc[-1]['zipB']) / 2
            # print(p2t_high, p2t_t10, p2t_t15, p2t_t20)
            # print('{}-{}最高收益{}%，首超10%持续{}min，首超15%持续{}min，首超20%持续{}min'.
            #       format(buyDay, PN, maxRatio, t10, t15, t20))
        # elif PN == 'p2' and buyDay == 'yst':
        #     p2y_high = maxRatio
        #     p2y_t10 = t10
        #     p2y_t15 = t15
        #     p2y_t20 = t20
        #     endRatioY = (df.iloc[-1]['zipA'] + df.iloc[-1]['zipB']) / 2
        # print(p2y_high, p2y_t10, p2y_t15, p2y_t20)
        # print('{}-{}最高收益{}%，首超10%持续{}min，首超15%持续{}min，首超20%持续{}min'.
        #       format(buyDay, PN, maxRatio, t10, t15, t20))
        print(df)
    return p2t_high, p2t_t10, p2t_t15, p2t_t20, endRatioT


def analyse_oneDay_singleOption(stock, goalDay):
    year = int(str(goalDay).split()[0].split('-')[0])
    month = int(str(goalDay).split()[0].split('-')[1])
    day = int(str(goalDay).split()[0].split('-')[2])
    for dirpath, dirnames, filenames in os.walk(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\option_strate'
                                                r'gies\option_hedge_strategy\strategy_an'
                                                r'alyse\{}_option_b'
                                                r'uyWay_data\{}\{}\{}\buyWays'.format(stock, year, month, day)):

        # print(filenames)
        # 若交易日的组合为16种，则当天对应了两个结束日
        if len(filenames) == 16:
            filenames_b = filenames[8:]
            filenames = filenames[:8]
        else:
            filenames_b = 0
        p2t_high, p2t_t10, p2t_t15, p2t_t20, endRatioT = get_time_length(filenames, dirpath)
        endDay = filenames[0][:10]

        if filenames_b == 0:
            print('\n{}在{}交易{}结束的期权：'.format(stock, goalDay, endDay))
            print('tod-p2最高收益{}%，首超10%持续{}min，首超15%持续{}min，首超20%持续{}min'.
                  format(p2t_high, p2t_t10, p2t_t15, p2t_t20))
            return p2t_high, p2t_t10, p2t_t15, p2t_t20, endRatioT, endDay
        else:
            p2t_highB, p2t_t10B, p2t_t15B, p2t_t20B, endRatioTB = get_time_length(filenames_b, dirpath)
            endDay_b = filenames_b[0][:10]
            print('\n{}在{}交易{}结束的期权：'.format(stock, goalDay, endDay))
            print('tod-p2最高收益{}%，首超10%持续{}min，首超15%持续{}min，首超20%持续{}min'.
                  format(p2t_high, p2t_t10, p2t_t15, p2t_t20))
            print('\n{}在{}交易{}结束的期权：'.format(stock, goalDay, endDay_b))
            print('tod-p2最高收益{}%，首超10%持续{}min，首超15%持续{}min，首超20%持续{}min'.
                  format(p2t_highB, p2t_t10B, p2t_t15B, p2t_t20B))
            return p2t_high, p2t_t10, p2t_t15, p2t_t20, endRatioT, endDay, \
                   p2t_highB, p2t_t10B, p2t_t15B, p2t_t20B, endRatioTB, endDay_b


def analyse_singleOption(stock, year_month):
    df = pd.DataFrame()
    year = int(str(year_month).split('-')[0])
    month = int(str(year_month).split('-')[1])
    try:
        days = os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\Ti'
                          r'ger\option_strategies\option_hedge_strategy\strateg'
                          r'y_analyse\{}_option_buyWay_data\{}\{}'.format(stock, year, month))
        days = [int(x) for x in days]
        days = sorted(days)
        for day in days:
            goalDay = str(pd.datetime(year, month, day))[:10]
            dates = analyse_oneDay_singleOption(stock, goalDay)
            if len(dates) == 12:
                p2t_high, p2t_t10, p2t_t15, p2t_t20, endRatioT, endDay, \
                p2t_highB, p2t_t10B, p2t_t15B, p2t_t20B, endRatioTB, endDay_b = dates
                goal_end = '{} / {}'.format(goalDay, endDay)
                goal_endB = '{} / {}'.format(goalDay, endDay_b)
                df.loc[df.shape[0], 'goal_end'] = goal_end
                df.loc[df.shape[0] - 1, 'p2t_high'] = p2t_high
                df.loc[df.shape[0] - 1, 'p2t_t10'] = p2t_t10
                df.loc[df.shape[0] - 1, 'p2t_t15'] = p2t_t15
                df.loc[df.shape[0] - 1, 'p2t_t20'] = p2t_t20
                df.loc[df.shape[0] - 1, 'endRatioT'] = endRatioT

                df.loc[df.shape[0], 'goal_end'] = goal_endB
                df.loc[df.shape[0] - 1, 'p2t_high'] = p2t_highB
                df.loc[df.shape[0] - 1, 'p2t_t10'] = p2t_t10B
                df.loc[df.shape[0] - 1, 'p2t_t15'] = p2t_t15B
                df.loc[df.shape[0] - 1, 'p2t_t20'] = p2t_t20B
                df.loc[df.shape[0] - 1, 'endRatioT'] = endRatioTB
            elif len(dates) == 6:
                p2t_high, p2t_t10, p2t_t15, p2t_t20, endRatioT, endDay = dates
                goal_end = '{} / {}'.format(goalDay, endDay)
                df.loc[df.shape[0], 'goal_end'] = goal_end
                df.loc[df.shape[0] - 1, 'p2t_high'] = p2t_high
                df.loc[df.shape[0] - 1, 'p2t_t10'] = p2t_t10
                df.loc[df.shape[0] - 1, 'p2t_t15'] = p2t_t15
                df.loc[df.shape[0] - 1, 'p2t_t20'] = p2t_t20
                df.loc[df.shape[0] - 1, 'endRatioT'] = endRatioT
            print(df)
        print(df)
        return df
    except:
        return 'no'


if __name__ == '__main__':
    year_month = '2023-02'
    for stockName in ['SPY', 'QQQ', 'TSLA', 'AAPL', 'AMZN', 'META']:
    # for stockName in ['AAPL']:
        df = analyse_singleOption(stockName, year_month)
        if str(df) == 'no':
            print('{}无{}交易记录！！！'.format(year_month, stockName))
            pass
        else:
            '''保存文件'''
            way = r'C:\Users\17720\Desktop\python\financial engineer\Tiger\option_strategies\option_hed' \
                  r'ge_strategy\strategy_analyse\AAA_singleOption_analyseData\{}'.format(year_month)
            try:
                os.makedirs(way)
            except:
                pass
            df.to_csv(r'{}\{}'.format(way, stockName), index=False, encoding='utf-8-sig')
