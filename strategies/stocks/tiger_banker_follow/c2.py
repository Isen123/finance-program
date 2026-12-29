import pandas as pd
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
df = pd.read_csv(r'C:\Users\17720\Desktop\Python\xbx_stock\America\2019-10-26\last\AMAG')
df['v_3']=df['收'].diff(3)/df['收']*100
for index, row in df.iterrows():
    if row['当前对开涨幅'] > 1.1 or row['当前对低涨幅'] > 1.1:
        buy_t = row['时间']
        buy_price = row['收']
        df = df[df['时间'] >= buy_t]
        break
df['滚动最高'] = df['高'].expanding().max()
df['当前对高跌幅'] = df['低'] / df['滚动最高']
for index, row in df.iterrows():
    if row['当前对高跌幅'] < 0.98:
        sell_t = row['时间']
        sell_prince = round(row['高'] * 0.98, 3)
        gain = round(sell_prince/buy_price,3)
        buy_time=str(buy_t).split()[1]
        sell_time = str(sell_t).split()[1]
        print('buy it at {}--{} sell at {}--{}, gain={}'.
              format( buy_time, buy_price, sell_time, sell_prince, gain))
        print(df)
        break
