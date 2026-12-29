import pandas as pd

# 基础设置
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 350)


def xxx(the_time, price_list, cp_list, ratio_list):
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engine'
                     r'er\Tiger\Lighthouse_Option\month_cp\{}'.format(the_time))
    df = df.reset_index(inplace=False, drop=True)

    # print(df)

    def calculate(num):
        # 开盘价高于条件则按开盘价，否则，若最高价高于条件价则按条件价，最后按收盘价
        for index, row in df.iterrows():
            # 若开盘大于目标价或跌超50%直接卖出
            # if row['open'] >= num or row['open'] <= -45:
            if row['open'] >= num:
                df.loc[index, '{}pri'.format(num)] = df.loc[index, 'open']
            elif row['high'] >= num:
                df.loc[index, '{}pri'.format(num)] = num
            else:
                df.loc[index, '{}pri'.format(num)] = df.loc[index, 'close']

    month_data = pd.DataFrame([[000, 000, 000]], columns=['message', 'pro', 're'])
    for i in price_list:
        calculate(i)
        for a in cp_list:
            df['{}pri-{}cp'.format(i, a)] = df['{}pri'.format(i)]
        for index, row in df.iterrows():
            for cp in cp_list:
                if row['cp_ratio'] > cp:
                    df.loc[index, '{}pri-{}cp'.format(i, cp)] = 0

        for a in cp_list:
            for b in ratio_list:
                df['{}pri-{}cp-{}ra'.format(i, a, b)] = round(
                    (b * (1 + df['{}pri-{}cp'.format(i, a)] / 100) + 1 - b).cumprod(), 3)
                max_re = df['{}pri-{}cp-{}ra'.format(i, a, b)].min()
                result = df.iloc[-1]['{}pri-{}cp-{}ra'.format(i, a, b)]
                add_date = pd.DataFrame([['{}pri-{}cp-{}ra'.format(i, a, b), result, max_re]],
                                        columns=['message', 'pro', 're'])
                month_data = month_data.append(add_date)

    # print(df)
    month_data = month_data.reset_index(inplace=False, drop=True)
    month_data = month_data.drop(month_data.index[0])
    month_data = month_data.reset_index(inplace=False, drop=True)
    # month_data = month_data.sort_values(by='pro')
    # month_data = month_data.reset_index(inplace=False, drop=True)
    month_data = month_data.rename(
        columns={'pro': '{} pro'.format(the_time), 're': '{} re'.format(the_time)})
    # print(month_data)
    return month_data


if __name__ == '__main__':
    times = ['2022-01', '2204', '2022-03']
    the_time = '2022-01'
    price_list = [100, 150, 180]
    cp_list = [0.70, 0.71, 0.72, 0.73, 0.74]
    ratio_list = [0.4]
    xxx(the_time, price_list, cp_list, ratio_list)
    i = 0
    long = len(times)
    dfx = xxx(times[i], price_list, cp_list, ratio_list)
    while long > i + 1:
        i += 1
        dfx1 = xxx(times[i], price_list, cp_list, ratio_list)
        dfx = pd.merge(dfx, dfx1, on='message')
    dfx['pro'] = 1
    for x in times:
        dfx['pro'] = dfx['pro'] * dfx['{} pro'.format(x)]
        dfx['pro'] = round(dfx['pro'], 3)
    dfx = dfx.sort_values(by='pro')
    dfx = dfx.reset_index(inplace=False, drop=True)
    # 综合表
    print(dfx)
    dfy = dfx
    for x in times:
        del dfy['{} re'.format(x)]
    # 无回撤表简表
    print(dfy)
