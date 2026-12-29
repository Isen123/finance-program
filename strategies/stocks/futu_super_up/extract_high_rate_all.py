import pandas as pd
import os
import re
import datetime

pd.set_option('expand_frame_repr', False)


# pd.set_option('display.max_rows', 5000)


def extract_one_day(date, goal_rate):
    high_list = []
    file_list = []
    print('{}----{}:'.format(date, goal_rate))
    for i in range(0, 210):
        for dirpath, dirnames, filenames in os.walk(r'C:\Users\17720\Desktop\pytho'
                                                    r'n\financial engineer\Futu\stock'
                                                    r'_strategies\super_up\SU_data\all_te'
                                                    r'st\all_stock_dayK\p{}'.format(i)):
            for filename in filenames:
                dataPath = os.path.join(dirpath, filename)
                # print(dataPath)
                df = pd.read_csv(dataPath)
                stock_name = re.split(r'[\\]', dataPath)[-1]
                try:
                    df['changeRate'] = df['close'] / df['close'].shift(1) - 1
                    changeRate = df[df['time'] == '{} 12:00:00'.format(date)]['changeRate'].iloc[0]
                    if changeRate > goal_rate:
                        high_list.append(stock_name)
                except:
                    try:
                        df['changeRate'] = df['close'] / df['close'].shift(1) - 1
                        changeRate = df[df['time'] == '{} 13:00:00'.format(date)]['changeRate'].iloc[0]
                        if changeRate > goal_rate:
                            high_list.append(stock_name)
                    except:
                        file_list.append(stock_name)

                # print('high:{}'.format(high_list))
                # print('file:{}'.format(file_list))
    high_list_df = pd.DataFrame(high_list)
    print('high:{}'.format(high_list))
    print('file:{}'.format(file_list))
    # 保存文件
    if high_list:
        year = int(date.split('-')[0])
        month = int(date.split('-')[1])
        day = int(date.split('-')[2])
        way = (r'C:\Users\17720\Desktop\python\financial engineer\Futu\stock_strategies\super_up\SU_dat'
               r'a\all_test\all_high_list_test\r{}\{}\month{}'.format(int(goal_rate * 10), year, month))
        try:
            os.makedirs(way)
        except:
            pass
        high_list_df.to_csv(r'{}\day{}'.format(way, day), index=False, encoding='utf-8-sig')
    else:
        print('空集不存')
    return high_list


if __name__ == '__main__':
    #单日
    # extract_one_day('2024-01-02', 0.5)

    #遍历
    nan_day_list = []
    start_date = '2024-01-08'
    end_date = '2024-07-24'
    dates = pd.date_range(start=start_date, end=end_date)
    for date in dates:
        the_day = str(date.date())
        week = datetime.datetime.strptime(the_day, "%Y-%m-%d").weekday() + 1
        if week == 7 or week == 6:
            pass
        else:
            for goal in [0.5, 0.4, 0.3, 0.2]:
                high_list = extract_one_day(the_day, goal)
                if not high_list:
                    nan_day_list.append(the_day)
            print('nan_day:{}'.format(nan_day_list))

