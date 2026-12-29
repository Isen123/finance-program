import pandas as pd
from spider_15minute import spider_15minute_2part
import datetime

pd.set_option('display.max_rows', 50)
pd.set_option('expand_frame_repr', False)


def analyse_one_stock(stock, date, headerMessages):
    df0 = spider_15minute_2part(stock, headerMessages)
    time_list0 = list(df0['time'])
    time_list = []
    for t in time_list0:
        if t[11:] == '22:30:00':
            time_list.append(t[:10])
    #计算时间限定范围
    goal_day = date[:10]
    goal_index = time_list.index(goal_day)
    df0['time'] = pd.to_datetime(df0['time'])
    # date = datetime.datetime.strptime('{} 12:00:00'.format(time_list[goal_index]), '%Y-%m-%d %H:%M:%S')
    start_date = datetime.datetime.strptime('{} 12:00:00'.format(time_list[goal_index + 1]), '%Y-%m-%d %H:%M:%S')
    end_date_day1 = datetime.datetime.strptime('{} 12:00:00'.format(time_list[goal_index + 2]), '%Y-%m-%d %H:%M:%S')
    end_date = datetime.datetime.strptime('{} 12:00:00'.format(time_list[goal_index + 4]), '%Y-%m-%d %H:%M:%S')
    # print(start_date, end_date_day1, end_date)

    #取出限定范围df
    df = df0[df0['time'] > start_date]
    df = df[end_date > df['time']]
    df = df.reset_index(drop=True)
    df_day1 = df[end_date_day1 > df['time']]
    df_day1 = df_day1.reset_index(drop=True)
    print(df)
    #计算买入
    open_price = df.iloc[0]['open']
    open_price09 = open_price * 0.9
    goal_sell_price = open_price09 * 1.2
    buy_situation = 'no'
    buyT = 0
    sellT = 0
    yield_rate = 1
    #判断能否成功买入，买入只在day1判断
    for index, row in df_day1.iterrows():
        if row['low'] < open_price09:
            df.loc[index, 'buySit'] = 'buy_in'
            buyT = row['time']
            buy_situation = 'only_in'
            break
    #若买入,判断能否成功卖出
    if buy_situation == 'only_in':
        for index, row in df.iterrows():
            if row['high'] > goal_sell_price:
                df.loc[index, 'sellSit'] = 'sell_out'
                sellT = row['time']
                buy_situation = 'success_sell'
                break
    # 若收盘卖出计算收益率
    if buy_situation == 'only_in':
        end_price = df.iloc[-1]['close']
        print(end_price, open_price09)
        yield_rate = end_price / open_price09
    elif buy_situation == 'success_sell':
        #若卖时>买时则策略成功
        if sellT > buyT:
            yield_rate = 1.2
        elif sellT == buyT:
            buy_situation = 'manual_survey'
        elif sellT < buyT:
            buy_situation = 'no'
    # print(df)
    # print(buy_situation)
    # print(buyT, sellT)
    # print(yield_rate)
    return buy_situation, yield_rate


def analyse_one_month(year, month, qual_rate, headerMessages):
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\stock_strategies\super_up_sombrero\SS_da'
                     r'ta\all_test\SU_qua_list\r{}\year_{}\month_{}'.format(int(qual_rate * 10), year, int(month)))
    del df['success'], df['notPassReason'], df['hiRateD2'], df['opRateD2']
    for index, row in df.iterrows():
        stock = row['name']
        date = row['time']
        print('15min级{}的{}正在爬取分析'.format(date, stock))
        buy_situation, yield_rate = analyse_one_stock(stock, date, headerMessages)
        df.loc[index, 'situation'] = buy_situation
        df.loc[index, 'yieldRate'] = yield_rate
    print(df)


if __name__ == '__main__':
    the_headerMessages = [
        'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE3MjM0MTc4MzAsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoieFNsMmtLUHNUVWZiU1BWcWpZdzdDeHprM2ZNOEZBIn0.9zSA-lpwcN0FDCDVRcbCYP8u7F6ieiRkiWt5KfRBQvbyjwgw9yMSG7CLjWvQ5McOCwLshCXFaJqDffCEZL-x0w'
    ]
    # analyse_one_stock('MSOX', '2024-01-12', the_headerMessages)
    analyse_one_month('2024', '02', 0.2, the_headerMessages)
    # for i in range(1,8):
    #     analyse_one_month('2024', '0{}'.format(i), 0.2, the_headerMessages)
