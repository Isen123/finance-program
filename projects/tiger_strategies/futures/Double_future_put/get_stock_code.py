from futu import *
import pandas

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
pd.set_option('display.max_columns', 50)
pd.set_option('display.float_format', lambda x: '%.4f' % x)

"""
本页函数用于获取当日交易的期权合约的option_code
"""

def get_recently_strike_time(stock_code):
    quote_ctx = OpenQuoteContext(host='127.0.0.2', port=11111)  # 创建行情对象
    option = quote_ctx.get_option_chain('US.{}'.format(stock_code),
                                        index_option_type=IndexOptionType.NORMAL,
                                        start=None,
                                        end=None,
                                        option_type=OptionType.PUT,
                                        option_cond_type=OptionCondType.WITHIN,  # 价内：WITHIN，价外：OUTSIDE
                                        data_filter=None)
    quote_ctx.close()  # 关闭对象，防止连接条数用尽
    df = pd.DataFrame(list(option)[1])
    recently_strike_time = df.iloc[0]['strike_time']
    print(recently_strike_time)
    return recently_strike_time


def get_within_option(stock_code, option_time):
    quote_ctx = OpenQuoteContext(host='127.0.0.2', port=11111)  # 创建行情对象
    option = quote_ctx.get_option_chain('US.{}'.format(stock_code),
                                        index_option_type=IndexOptionType.NORMAL,
                                        start=option_time,
                                        end=option_time,
                                        option_type=OptionType.PUT,
                                        option_cond_type=OptionCondType.WITHIN,  # 价内：WITHIN，价外：OUTSIDE
                                        data_filter=None)
    quote_ctx.close()  # 关闭对象，防止连接条数用尽
    df = pd.DataFrame(list(option)[1])
    print(df)


def get_outside_option(stock_code, option_time):
    quote_ctx = OpenQuoteContext(host='127.0.0.2', port=11111)  # 创建行情对象
    option = quote_ctx.get_option_chain('US.{}'.format(stock_code),
                                        index_option_type=IndexOptionType.NORMAL,
                                        start=option_time,
                                        end=option_time,
                                        option_type=OptionType.PUT,
                                        option_cond_type=OptionCondType.OUTSIDE,  # 价内：WITHIN，价外：OUTSIDE
                                        data_filter=None)
    quote_ctx.close()  # 关闭对象，防止连接条数用尽
    df = pd.DataFrame(list(option)[1])
    print(df)


quote_ctx = OpenQuoteContext(host='127.0.0.2', port=11111)  # 创建行情对象
option = quote_ctx.subscribe('US.UVXY210305P10000',
                             [SubType.ORDER_BOOK],  # QUOTE:基础报价,ORDER_BOOK:摆盘,TICKER:逐笔,RT:分时,K_DAY:日K,K_5M:5分K
                             is_first_push=True,
                             subscribe_push=True,
                             is_detailed_orderbook=False,
                             extended_time=False)
print(option)
quote_ctx.close()
# get_recently_strike_time('UVXY')
# get_within_option('UVXY','2021-3-5')
