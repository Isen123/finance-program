import pandas as pd
import numpy as np
import os

pd.set_option('expand_frame_repr', False)


# pd.set_option('display.max_rows', 5000)


def analyse_oneDay_oneStock(stock, date):
    stock_name_df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\stock_strategies\su'
                                r'per_up_sombrero\SS_data\all_test\all_stock_name')
    row_index, col_index = np.where(stock_name_df.values == stock)
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\stock_strategies\super_u'
                     r'p_sombrero\SS_data\all_test\all_stock_dayK\p{}\{}'.format(row_index[0], stock))
    df['changeRate'] = df['close'] / df['close'].shift(1) - 1
    # print(df)
    # # 计算目标日已过几天
    try:
        goal_day = '{} 12:00:00'.format(date)
        goal_index = df[df['time'] == goal_day].index[0]
    except:
        goal_day = '{} 13:00:00'.format(date)
        goal_index = df[df['time'] == goal_day].index[0]
    end_index = df.shape[0] - 1
    # print(end_index)
    researchDays = end_index - goal_index
    # 检查前5日波动
    dfi = df.iloc[goal_index - 5:goal_index]
    max_5day = round(dfi['high'].max(), 3)
    min_5day = round(dfi['low'].min(), 3)
    change_5day = max_5day / min_5day - 1

    # 切出目标日
    goal_row = df[df.index == goal_index].iloc[0]
    # print(goal_row)
    # 检查成交额
    goal_volume = int(df[df.index == goal_index]['volume'].iloc[0] * df[df.index == goal_index]['close'].iloc[0])

    # 检查当日回落
    fall_rate = round(goal_row['close'] / goal_row['high'], 3)

    # 分情况
    open_rate_d1 = 0
    high_rate_d1 = 0
    open_rate_d2 = 0
    high_rate_d2 = 0

    if researchDays >= 1:
        #切出第一日
        day1_row = df[df.index == goal_index + 1].iloc[0]
        open_rate_d1 = round(day1_row['open'] / goal_row['close'] - 1, 3)
        high_rate_d1 = round(day1_row['high'] / goal_row['close'] - 1, 3)
    if researchDays >= 2:
        day2_row = df[df.index == goal_index + 2].iloc[0]
        open_rate_d2 = round(day2_row['open'] / goal_row['close'] - 1, 3)
        high_rate_d2 = round(day2_row['high'] / goal_row['close'] - 1, 3)
    return (researchDays, goal_volume, fall_rate, change_5day,
            open_rate_d1, high_rate_d1, open_rate_d2, high_rate_d2)


def extract_one_day_qualification(date, qual_rate, open_goal_rate):
    year = int(date.split('-')[0])
    month = int(date.split('-')[1])
    day = int(date.split('-')[2])
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\stock_str'
                     r'ategies\super_up_sombrero\SS_data\all_test\all_high_list_'
                     r'test\r{}\{}\month{}\day{}'.format(int(qual_rate * 10), year, month, day))
    df.rename(columns={'0': 'name'}, inplace=True)
    #整理表格
    for index, row in df.iterrows():
        stock = row['name']
        (researchDays, goal_volume, fall_rate, change_5day,
         open_rate_d1, high_rate_d1, open_rate_d2, high_rate_d2) = analyse_oneDay_oneStock(stock, date)
        #导入0日变量
        df.loc[index, 'volume'] = goal_volume
        df.loc[index, 'srD'] = researchDays
        df.loc[index, 'fall'] = fall_rate
        df.loc[index, 'change5'] = change_5day
        df.loc[index, 'opRateD1'] = open_rate_d1
        df.loc[index, 'hiRateD1'] = high_rate_d1

        df.loc[index, 'opRateD2'] = open_rate_d2
        df.loc[index, 'hiRateD2'] = high_rate_d2
    #筛选合格
    for index, row in df.iterrows():
        notPassReason = []
        if row['volume'] < 10000000:
            notPassReason.append("lowVolum")
        if row['fall'] < 0.6:
            notPassReason.append("bigFall")
        if row['change5'] > 1.2:
            notPassReason.append("max5")
        if row['opRateD1'] > 0.8:
            notPassReason.append("hugeUP")
        d1_rate = round((row['hiRateD1'] + 1) / (row['opRateD1'] + 1) - 1, 3)
        # if d1_rate > 0.2 and row['opRateD1'] < open_goal_rate:
        #     notPassReason.append("day1Pass")
        if row['opRateD1'] < open_goal_rate:
            notPassReason.append("NoOpenUp")
        df.loc[index, 'notPassReason'] = str(notPassReason)
    #判断成败
    for index, row in df.iterrows():
        notPassReason = row['notPassReason']
        # notPassReason=ast.literal_eval(notPassReason)
        d1_rate = round((row['hiRateD1'] + 1) / (row['opRateD1'] + 1) - 1, 3)
        if notPassReason == '[]':
            if d1_rate > 0.2 and row['opRateD1'] > open_goal_rate:
                df.loc[index, 'success'] = 'd1success:{}'.format(d1_rate)
            else:
                df.loc[index, 'success'] = 'd1fail:{}'.format(d1_rate)
        else:
            df.loc[index, 'success'] = 'd1noq:{}'.format(d1_rate)

    # print(df)
    return df


def extract_one_month_qualification(year, month, qual_rate, open_goal_rate):
    day_list = []
    for (dirpath, dirnames,
         filenames) in os.walk(r'C:\Users\17720\Desktop\python\financial engineer\Futu\sto'
                               r'ck_strategies\super_up_sombrero\SS_data\all_test\all_high_'
                               r'list_test\r{}\{}\month{}'.format(int(qual_rate * 10), year, int(month))):
        for filename in filenames:
            dataPath = os.path.join(dirpath, filename)
            day = dataPath.split('y')[-1]
            day_list.append(int(day))
    day_list.sort()
    df_SU = pd.DataFrame()
    for day in day_list:
        if day < 10:
            day = '0{}'.format(day)
        print('{}-{}-{}_______________________________________________'.format(year, month, day))
        df = extract_one_day_qualification('{}-{}-{}'.format(year, month, day), qual_rate, open_goal_rate)
        for index, row in df.iterrows():
            if row['notPassReason'] == '[]':
                df_SU = pd.concat([df_SU, pd.DataFrame([row])], ignore_index=True)
                df_SU.loc[len(df_SU) - 1, 'time'] = '{}-{}-{}'.format(year, month, day)
                # print(df_SU)
    way = (r'C:\Users\17720\Desktop\python\financial engineer\Futu\stock_strategies\super_u'
           r'p_sombrero\SS_data\all_test\SU_qua_list\r{}\year_{}').format(int(qual_rate * 10), year)
    try:
        os.makedirs(way)
    except:
        pass
    df_SU.to_csv(r'{}\month_{}'.format(way, int(month)), index=False, encoding='utf-8-sig')
    print(df_SU)


if __name__ == '__main__':
    # analyse_oneDay_oneStock('PIRS', '2024-01-02')
    # df = extract_one_day_qualification('2024-05-13', 0.3, 0.1)
    # extract_one_month_qualification('2024', '07', 0.2, 0.1)

    for i in range(1, 8):
        extract_one_month_qualification('2024', '0{}'.format(i), 0.2, 0.1)
