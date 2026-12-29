import urllib3
from futu import *
from basic_tools_FUTU.account_information import get_position, get_orders
from basic_tools_FUTU.order_option import option_limit_order, option_code_limit_order

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def calculate_position(account, trd_ctx, df_buy, REAL):
    # 获取订单表格和持仓表格
    df_orders = get_orders(account, trd_ctx, REAL)
    df_position = get_position(account, trd_ctx, REAL)
    df_position = df_position[['code', 'stock_name', 'qty', 'can_sell_qty']]
    # 计算需卖出数量
    for index, row in df_position.iterrows():
        stock_name = row['code'][3:]
        sell_order_qty = 0
        for in_index, in_row in df_orders.iterrows():
            if in_row['code'][3:] == stock_name and in_row['trd_side'] == 'SELL':
                sell_order_qty += in_row['qty']
        df_position.loc[index, 'sell_order_qty'] = sell_order_qty
    # 识别df_position每一行的股票名
    for index, row in df_position.iterrows():
        stock_code = row['code'][3:]
        x = 0
        for word in stock_code:
            if word.isdigit():
                break
            x += 1
        name = stock_code[:x]
        df_position.loc[index, 'name'] = name
    # 将目标收益率添加给df_position
    for index, row in df_position.iterrows():
        for in_index, in_row in df_buy.iterrows():
            if row['name'] == in_row['name']:
                df_position.loc[index, 'xOpen'] = in_row['xOpen']
                df_position.loc[index, 'goalRate'] = in_row['goalRate']
                df_position.loc[index, 'goalPrice'] = in_row['goalPrice']
    if df_position.empty:
        print('SELL不存在需卖出的订单')
    else:
        df_position['need_sell_qty'] = df_position['qty'] - df_position['sell_order_qty']
        # print(df_position)
    return df_position


def sell_order(account, trd_ctx, df_buy, REAL):
    while True:
        try:
            df_position = calculate_position(account, trd_ctx, df_buy, REAL)
            if df_position.empty:
                pass
            else:
                for index, row in df_position.iterrows():
                    if row['need_sell_qty'] != 0:
                        option_code = str(row['code'][3:])
                        option_code_limit_order(account, trd_ctx, option_code, 'SELL',
                                                row['need_sell_qty'], row['goalPrice'], REAL=REAL)
            break
        except:
            print('sell_flow运行故障......')
            time.sleep(1)


def sell_flow(account, trd_ctx, df_buy, REAL):
    while True:
        print('SELL报时:{}'.format(pd.datetime.now()))
        sell_order(account, trd_ctx, df_buy, REAL)
        open_situation = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strateg'
                                     r'ies\weightPrice_stratege\implement\monitor_open_situation')
        open_situation = open_situation.iloc[0][0]
        print('运行状态:{}======================='.format(open_situation))
        if open_situation == 'close':
            sell_order(account, trd_ctx, df_buy, REAL)
            break
        time.sleep(3.1)


if __name__ == '__main__':
    # 测试性获取
    test_df_buy = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Fut'
                              r'u\option_strategies\weightPrice_stratege\implement\test_df_buy')
    the_trd_ctx = OpenSecTradeContext(filter_trdmarket=TrdMarket.US, host='127.0.0.1',
                                      port=11111, security_firm=SecurityFirm.FUTUSECURITIES)
    ret, data = the_trd_ctx.unlock_trade('917314')
    the_REAL = False
    if the_REAL:
        the_account = 281756460281221119
    else:
        the_account = 4870882
    the_endHour = 4
    the_buyDay = '2023-06-28'
    the_endDay = '2023-06-28'
    the_stock_list = ['SPY', 'QQQ']
    the_gapPrice_list = [1, 1]
    # calculate_position(the_account, the_trd_ctx, test_df_buy, the_REAL)
    # sell_order(the_account, the_trd_ctx, test_df_buy, the_REAL)
    sell_flow(the_account, the_trd_ctx, test_df_buy, the_REAL)
    # 关闭链接
    the_trd_ctx.close()
