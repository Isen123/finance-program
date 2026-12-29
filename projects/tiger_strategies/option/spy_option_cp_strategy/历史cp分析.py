import pandas as pd

# 基础设置
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 35)


def clear_month_data(month):
    df = pd.read_csv(r'C:\Users\17720\Desktop\期权\CBOE_O_SPY_2020{}_1day.csv'.format(month))

    dates0 = list(df['date'])
    dates = []
    [dates.append(i) for i in dates0 if not i in dates]

    month_data = pd.DataFrame([[1, 2]], columns=['day', 'cp_ratio'])
    for i in dates:
        dfx = df[df['date'] == i]
        dfx_call = dfx[dfx['OptionType'] == 'call']
        dfx_put = dfx[dfx['OptionType'] == 'put']
        call_vol = dfx_call['volume'].sum()
        put_vol = dfx_put['volume'].sum()
        cp_ratio = call_vol / put_vol
        add_date = pd.DataFrame([[i, cp_ratio]], columns=['day', 'cp_ratio'])
        month_data = month_data.append(add_date)
    # month_data.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\OKEx\dfx', index=False)
    # month_data = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\OKEx\dfx')
    month_data = month_data.reset_index(inplace=False, drop=True)
    month_data = month_data.drop(month_data.index[0])
    month_data = month_data.reset_index(inplace=False, drop=True)
    # print(month_data)

    spy_df = pd.read_csv(r'/financial engineer/Tiger/option_strategies/spy_option_cp_strategy/new_coin_1h/SPY')
    spy_time = list(spy_df['time'])
    time_index_list = []
    for i in spy_time:
        spy_month = i.split('-')[1]
        if spy_month == month:
            time_index_list.append(spy_time.index(i))
    start_index = time_index_list[0]
    end_index = time_index_list[-1]
    spy_df = spy_df.loc[int(start_index):int(end_index)]
    spy_df = spy_df.reset_index(inplace=False, drop=True)
    # print(spy_df)
    df = pd.concat([spy_df, month_data], axis=1)
    df['yest_close'] = df['close'].shift(1)
    df['yest_cp'] = df['cp_ratio'].shift(1)
    df = df.dropna(axis=0, how='any')
    df = df.drop(['cp_ratio'], axis=1)
    df = df.drop(['day'], axis=1)
    df['max_inc'] = (df['high'] - df['yest_close']) * 100 / df['yest_close']
    df['max_dec'] = (df['low'] - df['yest_close']) * 100 / df['yest_close']
    df['end_change'] = (df['close'] - df['yest_close']) * 100 / df['yest_close']
    df['0.65p'] = df['0.7p'] = df['0.9c'] = df['0.95c'] = 1

    for index, row in df.iterrows():
        if row['yest_cp'] <= 0.65:
            df.loc[index, '0.65p'] = 'yes'
        if row['yest_cp'] <= 0.7:
            df.loc[index, '0.7p'] = 'yes'
        if row['yest_cp'] >= 0.9:
            df.loc[index, '0.9c'] = 'yes'
        if row['yest_cp'] >= 0.95:
            df.loc[index, '0.95c'] = 'yes'
    print(df)


if __name__ == '__main__':
    # for i in range(2, 13):
    #     if i < 10:
    #         i = '0{}'.format(i)
    #     else:
    #         i = str(i)
    #     clear_month_data(i)

    clear_month_data('11')
