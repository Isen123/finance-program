import pandas as pd
from tigeropen.common.consts import (  # 语言
    # 市场
    BarPeriod,  # k线周期
)  # 复权类型
from tigeropen.examples.quote_client_demo import openapi_client

# 显示所有列(参数设置为None代表显示所有行，也可以自行设置数字)
pd.set_option('display.max_columns', None)
# 显示所有行
pd.set_option('display.max_rows', None)
# 禁止自动换行(设置为Flase不自动换行，True反之)
pd.set_option('expand_frame_repr', False)


def grasp_it(name,month,day):
    df = openapi_client.get_future_bars(['{}'.format(name)], period=BarPeriod.ONE_MINUTE,
                                        begin_time='2020-{}-{} 09:05:00'.format(month,day),
                                        end_time='2020-{}-{} 21:29:00'.format(month,int(day)))
    df['time'] = pd.to_datetime(df['latest_time'], unit='ms', origin=pd.Timestamp('1970-01-01 08:00:00'))
    df = df[['time', 'open', 'close', 'high', 'low', 'volume']]
    df = df.iloc[::-1]
    df.to_csv(r'C:\Users\17720\Desktop\Python\Tiger\API\retest\histoy\CN\2020-0{}-{}'.format(month,day),index=False)
    return df

for i in range(19,20):
    try:
        df=grasp_it('CN2003',3,i)
        # print(df)
    except:
        print('wrong')

