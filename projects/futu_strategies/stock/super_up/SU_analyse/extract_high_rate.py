import pandas as pd
import os

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)


def extract_one_day(date):
    high_list = []
    year = int(date.split('-')[0])
    month = int(date.split('-')[1])
    day = int(date.split('-')[2])
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\stock_strategies\super'
                     r'_up\SU_data\change_rate_list\year_{}\month_{}\day_{}'.format(year, month, day))
    print(df)
    for index, row in df.iterrows():
        if row['changeRate'] > 0.5:
            print(row['symbol'])
            high_list.append(row['symbol'])
    print(high_list)
    high_list_df = pd.DataFrame(high_list)
    print(high_list_df)
    # 创建文件夹
    try:
        os.makedirs(r'C:\Users\17720\Desktop\python\financial engineer\Futu\stock_'
                    r'strategies\super_up\SU_data\high_rate_list\year_{}\month_{}'.format(year, month))
    except:
        pass
    high_list_df.to_csv(r'C:\Users\17720\Desktop\python\financial engi'
                        r'neer\Futu\stock_strategies\super_up\SU_data\high_rate'
                        r'_list\year_{}\month_{}\day_{}'.format(year, month, day),
                        index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    extract_one_day('2024-07-26')
