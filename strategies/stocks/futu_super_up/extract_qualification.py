import pandas as pd
from SU_spider_stock import get_stock_day_tiger
import os

pd.set_option('expand_frame_repr', False)
# pd.set_option('display.max_rows', 5000)


def analyse_oneDay_oneStock(stock, date, headerMessages):
    df = get_stock_day_tiger(stock, headerMessages)
    df['changeRate'] = df['close'] / df['close'].shift(1) - 1
    # print(df)
    # 计算目标日已过几天
    goal_day = '{} 12:00:00'.format(date)
    goal_index = df[df['time'] == goal_day].index[0]
    end_index = df.shape[0] - 1
    # print(end_index)
    researchDays = end_index - goal_index
    #检查前5日波动
    dfi = df.iloc[goal_index - 5:goal_index]
    max_5day_up = dfi['changeRate'].max()
    # 切出目标日
    goal_row = df[df.index == goal_index].iloc[0]
    # print(goal_row)
    # 检查成交额
    goal_volume = int(df[df.index == goal_index]['volume'].iloc[0] * df[df.index == goal_index]['close'].iloc[0])

    # 检查当日回落
    fall_rate = round(goal_row['close'] / goal_row['high'], 3)

    #分情况
    if researchDays == 0:
        return goal_volume, researchDays, fall_rate, max_5day_up
    else:
        #切出第一日
        day1_row = df[df.index == goal_index + 1].iloc[0]
        open_rate_d1 = round(day1_row['open'] / goal_row['close'] - 1, 3)
        high_rate_d1 = round(day1_row['high'] / goal_row['close'] - 1, 3)
        if researchDays == 1:
            return goal_volume, researchDays, fall_rate, max_5day_up, day1_row, open_rate_d1, high_rate_d1
        else:
            day2_row = df[df.index == goal_index + 2].iloc[0]
            open_rate_d2 = round(day2_row['open'] / goal_row['close'] - 1, 3)
            high_rate_d2 = round(day2_row['high'] / goal_row['close'] - 1, 3)
            return (goal_volume, researchDays, fall_rate, max_5day_up, day1_row, open_rate_d1, high_rate_d1,
                    day2_row, open_rate_d2, high_rate_d2)


def extract_one_day_qualification(date, headerMessages):
    year = int(date.split('-')[0])
    month = int(date.split('-')[1])
    day = int(date.split('-')[2])
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\stock_strategi'
                     r'es\super_up\SU_data\high_rate_list\year_{}\month_{}\day_{}'.format(year, month, day))
    df.rename(columns={'0': 'name'}, inplace=True)
    #整理表格
    for index, row in df.iterrows():
        stock = row['name']
        oneDay_oneStock = analyse_oneDay_oneStock(stock, date, headerMessages)
        #导入0日变量
        goal_volume, researchDays, fall_rate, max_5day_up = \
            oneDay_oneStock[0], oneDay_oneStock[1], oneDay_oneStock[2], oneDay_oneStock[3]
        df.loc[index, 'volume'] = goal_volume
        df.loc[index, 'srD'] = researchDays
        df.loc[index, 'fall'] = fall_rate
        df.loc[index, 'max5'] = max_5day_up
        # 预命名
        df.loc[index, 'opRateD1'] = 0
        df.loc[index, 'hiRateD1'] = 0
        df.loc[index, 'opRateD2'] = 0
        df.loc[index, 'hiRateD2'] = 0
        #导入1日变量
        if researchDays >= 1:
            open_rate_d1, high_rate_d1 = oneDay_oneStock[5], oneDay_oneStock[6]
            df.loc[index, 'opRateD1'] = open_rate_d1
            df.loc[index, 'hiRateD1'] = high_rate_d1
        #导入2日变量
        if researchDays >= 2:
            open_rate_d2, high_rate_d2 = oneDay_oneStock[8], oneDay_oneStock[9]
            df.loc[index, 'opRateD2'] = open_rate_d2
            df.loc[index, 'hiRateD2'] = high_rate_d2
    #筛选合格
    for index, row in df.iterrows():
        notPassReason = []
        if row['volume'] < 50000000:
            notPassReason.append("lowVolum")
        if row['fall'] < 0.6:
            notPassReason.append("bigFall")
        if row['max5'] > 0.5:
            notPassReason.append("max5")
        d1_rate = round((row['hiRateD1'] + 1) / (row['opRateD1'] + 1) - 1, 3)
        if d1_rate > 0.2 and row['opRateD1'] <= 0.1:
            notPassReason.append("1dayUpButNoOpenUp")
        if row['opRateD1'] < 0.1 and row['opRateD2'] < 0.1:
            notPassReason.append("2dayNoOpenUp")
        df.loc[index, 'notPassReason'] = str(notPassReason)
    #判断成败
    for index, row in df.iterrows():
        notPassReason = row['notPassReason']
        # notPassReason=ast.literal_eval(notPassReason)
        d1_rate = round((row['hiRateD1'] + 1) / (row['opRateD1'] + 1) - 1, 3)
        d2_rate = round((row['hiRateD2'] + 1) / (row['opRateD2'] + 1) - 1, 3)
        if notPassReason == '[]':
            if d1_rate > 0.2 and row['opRateD1'] > 0.1:
                df.loc[index, 'success'] = 'd1success:{}'.format(d1_rate)
            elif d2_rate > 0.2 and row['opRateD2'] > 0.1:
                df.loc[index, 'success'] = 'd2success:{}'.format(d2_rate)
            else:
                df.loc[index, 'success'] = 'd1fail:{},d2fail:{}'.format(d1_rate, d2_rate)
        else:
            df.loc[index, 'success'] = 'd1noq:{},d2noq:{}'.format(d1_rate, d2_rate)

    print(df)


if __name__ == '__main__':
    the_headerMessages = [
        'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE3MjI1NjQ2NDgsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoiWVY4MmVyM3d3aTVuSjdTYjVJbmEzWWtUbWFncjhNIn0.EtmrTLCZqyWMzR0iefc_nwwAOXuFcMA7-juwfNmthVT-7SgP20czkCvUHena4Z1Z3-J85RslEZb2AAvx7u1GYg'
    ]
    # analyse_oneDay_oneStock('SHPW', '2024-07-08', the_headerMessages)
    # extract_one_day_qualification('2024-07-08', the_headerMessages)

    # #遍历一个月
    year = '2024'
    month = '07'
    day_list = []
    for dirpath, dirnames, filenames in os.walk(r'C:\Users\17720\Desktop\python\financial engineer\Futu\stock_'
                                                r'strategies\super_up\SU_data\high_rat'
                                                r'e_list\year_{}\month_{}'.format(year, int(month))):
        for filename in filenames:
            dataPath = os.path.join(dirpath, filename)
            day = dataPath.split('_')[-1]
            day_list.append(int(day))
    day_list.sort()
    for day in day_list:
        if day < 10:
            day = '0{}'.format(day)
        print('{}-{}-{}_______________________________________________'.format(year, month, day))
        extract_one_day_qualification('{}-{}-{}'.format(year,month,day), the_headerMessages)
