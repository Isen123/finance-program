from futu import *

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
pd.set_option('display.max_columns', 500)
pd.set_option('display.float_format', lambda x: '%.4f' % x)


def get_quote(option_code):
    quote_ctx = OpenQuoteContext(host='127.0.0.2', port=11111)
    quote_ctx.subscribe([option_code], [SubType.QUOTE])  # 订阅买卖摆盘类型，FutuOpenD开始持续收到服务器的推送
    time.sleep(1)  # 设置脚本接收FutuOpenD的推送持续时间为1秒
    df = quote_ctx.get_stock_quote(option_code)
    df = pd.DataFrame(list(df)[1])
    df.rename(columns={'data_date': 'new_coin_1h','data_time':'time', 'open_price': 'open', 'high_price': 'high',
                       'low_price': 'low', 'last_price': 'close', 'v': 'number'}, inplace=True)
    # df = df[['time', 'open', 'close', 'high', 'low', 'number', 'volume']]
    print(df)
    quote_ctx.close()  # 关闭当条连接，FutuOpenD会在1分钟后自动取消相应股票相应类型的订阅


get_quote('US.UVXY210305P10000')
