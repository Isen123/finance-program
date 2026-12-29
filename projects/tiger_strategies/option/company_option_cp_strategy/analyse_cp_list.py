from single_analyse import single_analys
import pandas as pd


def analyse(goal_day):
    df40 = df10 = df5 = pd.DataFrame()
    year = int(str(goal_day).split()[0].split('-')[0])
    month = int(str(goal_day).split()[0].split('-')[1])
    day = int(str(goal_day).split()[0].split('-')[2])
    # print(year, month, day)
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\option_strategies\company_op'
                     r'tion_cp_strategy\spider_CP_data\{}\month_{}\day_{}'.format(year, month, day))
    print(df)
    del df['nameCN']
    # 按cp指筛选
    for index, row in df.iterrows():
        if row['totalVolume'] >= 400000 and row['callPutRatio'] >= 4:
            df40 = df40.append(df.iloc[index])
        elif row['totalVolume'] >= 100000 and row['callPutRatio'] >= 7.5:
            df10 = df10.append(df.iloc[index])
        # elif row['totalVolume'] >= 50000 and row['callPutRatio'] >= 10:
        #     df5 = df5.append(df.iloc[index])
    df40 = df40.reset_index(inplace=False, drop=True)
    df10 = df10.reset_index(inplace=False, drop=True)
    # df5 = df5.reset_index(inplace=False, drop=True)
    print('↓40w级初选结果--------')
    print(df40)
    print('↓10w级初选结果--------')
    print(df10)
    # print('↓5w级初选结果---------')
    # print(df5)
    list = [40, 10]
    x = 0
    # 按多日内最大涨幅筛选
    for df in [df40, df10]:
        print('\n↓{}+ 复筛表------------------------------------'.format(list[x]))
        if df.empty:
            pass
        else:
            for index, row in df.iterrows():
                objection = row['symbol']
                goal_day = goal_day.replace('-', '')
                one_day_mount5, one_day_mount4, five_days_mount, \
                three_days_mount = single_analys(objection, goal_day)
                df.loc[index, 'one_day_mount5'] = one_day_mount5
                df.loc[index, 'one_day_mount4'] = one_day_mount4
                df.loc[index, 'five_days_mount'] = five_days_mount
                df.loc[index, 'three_days_mount'] = three_days_mount
                # 排除5天内涨幅大于10%
                if row['latestPrice'] > 1 and five_days_mount <= 0.1:
                    df.loc[index, 'success'] = 'yes'
                else:
                    df.loc[index, 'success'] = 'five day ratio>10% or price<=1'
        x += 1
        try:
            df = df[['symbol', 'callPutRatio', 'totalVolume',
                     'latestPrice', 'five_days_mount', 'success']]
            print(df)
        except:
            pass


if __name__ == '__main__':
    analyse('2022-11-26')
