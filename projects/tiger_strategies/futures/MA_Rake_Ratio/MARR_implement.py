import pandas as pd
from MA_Rake_Ratio.MARR_signal import sig,MA_num
from order_future import Order
import time
from datetime import date

"""
本策略通过对MA离散度的计算来看离散度，通过离散度决定采取更快和更慢的反应速度
本策略与TTSF策略异曲同工
"""

pd.set_option('expand_frame_repr', False)

# 公共信息
my_account = 20200114180859493

# 交易标的的信息
'''
2.只有name是查询变量，其他变量为交易变量
2.每天要检查endtime与name，是否对应，是否为合适
3.每天检查price变动
3.杠杆调整在order文件中
'''
A_price = 1500
A_symbol = 'ZW'
A_multiplier = 5000
A_endtime = 20201214
A_exchange = 'ECBOT'
A_name = 'CBOTZW'

# 定变量设置
test_time = 10
test_pass_time = 10
last_sig = 0
before_last_sig = 0


def in_implement(account, price, symbol, multiplier, endtime, exchange, name):
    """入场执行逻辑"""
    global situation
    print('last sig:{}, before last sig:{}'.format(last_sig, before_last_sig), '  udo:{}'.format(situation['udo'][0]),
          '  time:{}'.format(pd.datetime.now()))
    # 买入
    if last_sig > 0 > before_last_sig:
        print('Up in!')
        b = Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
                  endtime=endtime, exchange=exchange, position=situation['position'][0]).up_in()
        situation = pd.DataFrame({'udo': 'up', 'position': b}, pd.Index(range(1)))
        situation.to_csv(r'C:\Users\17720\Desktop\financial engineer\Tiger\API\basic_api\situation', index=False)

    # 卖出
    elif last_sig < 0 < before_last_sig:
        print('Down in!')
        b = Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
                  endtime=endtime, exchange=exchange, position=situation['position'][0]).down_in()
        situation = pd.DataFrame({'udo': 'down', 'position': b}, pd.Index(range(1)))
        situation.to_csv(r'C:\Users\17720\Desktop\financial engineer\Tiger\API\basic_api\situation', index=False)


def down_to_up_implement(account, price, symbol, multiplier, endtime, exchange, name):
    """空转多执行逻辑"""
    global situation
    print('Now is down:{}'.format(last_sig), '  udo:{}'.format(situation['udo'][0]),
          '  time:{}'.format(pd.datetime.now()))
    # 买入
    if last_sig > 0:
        x = 0
        for i in range(1, test_time + 1):
            return_signal = sig(MA_num, name=name)
            down_to_up_retest_signal = str(return_signal[0])
            print('{}th retest down to up:'.format(i), down_to_up_retest_signal)
            if float(down_to_up_retest_signal) > 0:
                x += 1
            time.sleep(3)
        print('Succeed {}/{}'.format(x, test_time))
        if x >= test_pass_time:
            print('We will down to up')
            b = Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
                      endtime=endtime, exchange=exchange, position=situation['position'][0]).down_to_up()
            situation = pd.DataFrame({'udo': 'up', 'position': b}, pd.Index(range(1)))
            situation.to_csv(r'C:\Users\17720\Desktop\financial engineer\Tiger\API\basic_api\situation', index=False)
        else:
            print('Retest defeat')


def up_to_down_implement(account, price, symbol, multiplier, endtime, exchange, name):
    """多转空执行逻辑"""
    global situation
    print('Now is up:{}'.format(last_sig), '  udo:{}'.format(situation['udo'][0]),
          '  time:{}'.format(pd.datetime.now()))
    if last_sig < 0:
        x = 0
        for i in range(1, test_time + 1):
            return_signal = sig(MA_num, name=name)
            up_to_down_retest_signal = str(return_signal[0])
            print('{}th retest up to down:'.format(i), up_to_down_retest_signal)
            if float(up_to_down_retest_signal) < 0:
                x += 1
            time.sleep(3)
        print('Succeed {}/{}'.format(x, test_time))
        if x >= test_pass_time:
            print('We will up to down')
            b = Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
                      endtime=endtime, exchange=exchange, position=situation['position'][0]).up_to_down()
            situation = pd.DataFrame({'udo': 'down', 'position': b}, pd.Index(range(1)))
            situation.to_csv(r'C:\Users\17720\Desktop\financial engineer\Tiger\API\basic_api\situation', index=False)
        else:
            print('Retest defeat')


def trade_a():
    global situation, last_sig, before_last_sig
    success = False
    while not success:
        try:
            return_signal = sig(MA_num, name=A_name)
            last_sig = round(return_signal[0], 4)
            before_last_sig = round(return_signal[1], 4)
            success = True
        except:
            success = False
    if situation['udo'][0] == 'out':
        in_implement(account=my_account, price=A_price, symbol=A_symbol,
                     multiplier=A_multiplier, endtime=A_endtime, exchange=A_exchange, name=A_name)
    elif situation['udo'][0] == 'down':
        down_to_up_implement(account=my_account, price=A_price, symbol=A_symbol,
                             multiplier=A_multiplier, endtime=A_endtime, exchange=A_exchange, name=A_name)
    elif situation['udo'][0] == 'up':
        up_to_down_implement(account=my_account, price=A_price, symbol=A_symbol,
                             multiplier=A_multiplier, endtime=A_endtime, exchange=A_exchange, name=A_name)
    time.sleep(60)


# def close_a():
#     global situation
#     if situation['udo'][0] == 'up':
#         Order(account=my_account, price=A_price, symbol=A_symbol, multiplier=A_multiplier,
#               endtime=A_endtime, exchange=A_exchange, position=situation['position'][0]).close_up()
#     elif situation['udo'][0] == 'down':
#         Order(account=my_account, price=A_price, symbol=A_symbol, multiplier=A_multiplier,
#               endtime=A_endtime, exchange=A_exchange, position=situation['position'][0]).close_down()
#     situation = pd.DataFrame({'udo': 'out', 'position': 0}, pd.Index(range(2)))
#     situation.to_csv(r'C:\Users\17720\Desktop\financial engineer\Tiger\API\basic_tools_FUTU\situation', index=False)

def sleep():
    print('Close time...')
    time.sleep(2)
    print('Waiting for start...')
    time.sleep(2)


while True:
    t = pd.datetime.now()
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    weekday = date(year, month, day).weekday() + 1
    # 北京时间 早上8:00点开盘
    t1 = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 8, 1)
    # 北京时间 凌晨2:20点收盘
    t2 = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 2, 18)
    # 北京时间 晚上21：30开盘
    t3 = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 21, 31)
    # 北京时间 晚上20：45休盘
    t4 = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 20, 43)
    situation = pd.read_csv(r'C:\Users\17720\Desktop\financial engineer\Tiger\API\basic_api\situation', encoding='gbk')
    if t4 < t < t3 or t2 < t < t1:
        sleep()
    else:
        # 如果是周六，凌晨2：20收盘
        if weekday == 6:
            if t < t2:
                trade_a()
            else:
                sleep()
        # 如果是周日，不交易
        elif weekday == 7:
            sleep()
        # 如果是周一，早上8：00开盘
        elif weekday == 1:
            if t > t1:
                trade_a()
            else:
                sleep()
        else:
            trade_a()

