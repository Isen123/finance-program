from invite_basic_api.order import Order
from Momentum_breakthrough.MB_signal import sig
import pandas as pd
import time
"""
本策略为动量突破策略

"""

pd.set_option('expand_frame_repr', False)

# 公共信息
MB_num = 5
my_account = 20200114180859493
# MES信息
A_price = 1471
A_symbol = 'MES'
A_multiplier = 5
A_endtime = 20200619
A_exchange = 'GLOBEX'
# CN
B_price = 1045
B_symbol = 'CN'
B_multiplier = 1
B_endtime = 20200429
B_exchange = 'SGX'


def in_implement(account, price, symbol, multiplier, endtime, exchange):
    """穿过均线的入场执行逻辑"""
    global situation, up_sig, down_sig
    test_time = 7
    test_pass_time = 5
    success = False
    while not success:
        try:
            signal = sig(MB_num, '{}{}'.format(symbol, str(endtime)[2:6]))
            up_sig = str(signal[0])
            down_sig = str(signal[1])
            success = True
        except:
            pass
    print('0. up/down sig:{}/{}'.format(up_sig, down_sig), '  udo:', situation['udo'][0], '  time:', pd.datetime.now())
    # 做多
    if up_sig == 'up in!':
        x = 0
        for i in range(1, test_time + 1):
            signal = sig(MB_num, '{}{}'.format(symbol, str(endtime)[2:6]))
            up_sig = str(signal[0])
            print('2.{}th time check up in:'.format(i), up_sig)
            if up_sig == 'up in!':
                x += 1
        print('2.Up in signal succeed {}/{}'.format(x, test_time))
        if x >= test_pass_time:
            print('3.we will up in!')
            b = Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
                      endtime=endtime, exchange=exchange, position=situation['position'][0]).up_in()
            situation = pd.DataFrame({'udo': 'up', 'position': b}, pd.Index(range(1)))
            situation.to_csv(r'C:\Users\17720\Desktop\Python\Tiger\API\basic_api\situation', index=False)

    # 做空
    if down_sig == 'down in!':
        x = 0
        for i in range(1, test_time + 1):
            signal = sig(MB_num, '{}{}'.format(symbol, str(endtime)[2:6]))
            down_sig = str(signal[1])
            print('2.{}th time check down in:'.format(i), down_sig)
            if down_sig == 'down in!':
                x += 1
        print('2.Down in signal succeed {}/{}'.format(x, test_time))
        if x >= test_pass_time:
            print('3.we will down in!')
            b = Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
                      endtime=endtime, exchange=exchange, position=situation['position'][0]).down_in()
            situation = pd.DataFrame({'udo': 'down', 'position': b}, pd.Index(range(1)))
            situation.to_csv(r'C:\Users\17720\Desktop\Python\Tiger\API\basic_api\situation', index=False)


def up_to_down_implement(account, price, symbol, multiplier, endtime, exchange):
    """反转执行逻辑"""
    global situation, down_sig
    test_time = 7
    test_pass_time = 5
    success = False
    while not success:
        try:
            signal = sig(MB_num, '{}{}'.format(symbol, str(endtime)[2:6]))
            down_sig = str(signal[1])
            success = True
        except:
            pass
    print('0. up to down sig:{}'.format(down_sig), '  udo:', situation['udo'][0], '  time:', pd.datetime.now())
    # 做空
    if down_sig == 'down in!':
        x = 0
        for i in range(1, test_time + 1):
            signal = sig(MB_num, '{}{}'.format(symbol, str(endtime)[2:6]))
            down_sig = str(signal[1])
            print('2.{}th time check up to down:'.format(i), down_sig)
            if down_sig == 'down in!':
                x += 1
        print('2.up to down signal succeed {}/{}'.format(x, test_time))
        if x >= test_pass_time:
            print('3.we will up to down!')
            b = Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
                      endtime=endtime, exchange=exchange, position=situation['position'][0]).up_to_down()
            situation = pd.DataFrame({'udo': 'down', 'position': b}, pd.Index(range(1)))
            situation.to_csv(r'C:\Users\17720\Desktop\Python\Tiger\API\basic_api\situation', index=False)


def down_to_up_implement(account, price, symbol, multiplier, endtime, exchange):
    """反转执行逻辑"""
    global situation, up_sig
    test_time = 7
    test_pass_time = 5
    success = False
    while not success:
        try:
            signal = sig(MB_num, '{}{}'.format(symbol, str(endtime)[2:6]))
            up_sig = str(signal[0])
            success = True
        except:
            pass
    print('0. down to up sig:{}'.format(up_sig), '  udo:', situation['udo'][0], '  time:', pd.datetime.now())
    # 做多
    if up_sig == 'up in!':
        x = 0
        for i in range(1, test_time + 1):
            signal = sig(MB_num, '{}{}'.format(symbol, str(endtime)[2:6]))
            up_sig = str(signal[0])
            print('2.{}th time check down to up:'.format(i), up_sig)
            if up_sig == 'up in!':
                x += 1
        print('2.down to up signal succeed {}/{}'.format(x, test_time))
        if x >= test_pass_time:
            print('3.we will down to up!')
            b = Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
                      endtime=endtime, exchange=exchange, position=situation['position'][0]).down_to_up()
            situation = pd.DataFrame({'udo': 'up', 'position': b}, pd.Index(range(1)))
            situation.to_csv(r'C:\Users\17720\Desktop\Python\Tiger\API\basic_api\situation', index=False)


def trade_a():
    if situation['udo'][0] == 'out':
        in_implement(account=my_account, price=A_price, symbol=A_symbol,
                     multiplier=A_multiplier, endtime=A_endtime, exchange=A_exchange)
    elif situation['udo'][0] == 'up':
        up_to_down_implement(account=my_account, price=A_price, symbol=A_symbol,
                             multiplier=A_multiplier, endtime=A_endtime, exchange=A_exchange)
    elif situation['udo'][0] == 'down':
        down_to_up_implement(account=my_account, price=A_price, symbol=A_symbol,
                             multiplier=A_multiplier, endtime=A_endtime, exchange=A_exchange)


def close_a():
    global situation
    if situation['udo'][0] == 'up':
        Order(account=my_account, price=A_price, symbol=A_symbol, multiplier=A_multiplier,
              endtime=A_endtime, exchange=A_exchange, position=situation['position'][0]).close_up()
    elif situation['udo'][0] == 'down':
        Order(account=my_account, price=A_price, symbol=A_symbol, multiplier=A_multiplier,
              endtime=A_endtime, exchange=A_exchange, position=situation['position'][0]).close_down()
    situation = pd.DataFrame({'udo': 'out', 'position': 0}, pd.Index(range(1)))
    situation.to_csv(r'C:\Users\17720\Desktop\Python\Tiger\API\basic_api\situation', index=False)
    time.sleep(2)
    print('Rest time...')
    time.sleep(2)
    print('Waiting for start A50...')


def trade_b():
    if situation['udo'][0] == 'out':
        in_implement(account=my_account, price=B_price, symbol=B_symbol,
                     multiplier=B_multiplier, endtime=B_endtime, exchange=B_exchange)
    elif situation['udo'][0] == 'up':
        up_to_down_implement(account=my_account, price=B_price, symbol=B_symbol,
                             multiplier=B_multiplier, endtime=B_endtime, exchange=B_exchange)
    elif situation['udo'][0] == 'down':
        down_to_up_implement(account=my_account, price=B_price, symbol=B_symbol,
                             multiplier=B_multiplier, endtime=B_endtime, exchange=B_exchange)


def close_b():
    global situation
    if situation['udo'][0] == 'up':
        Order(account=my_account, price=B_price, symbol=B_symbol, multiplier=B_multiplier,
              endtime=B_endtime, exchange=B_exchange, position=situation['position'][0]).close_up()
    elif situation['udo'][0] == 'down':
        Order(account=my_account, price=B_price, symbol=B_symbol, multiplier=B_multiplier,
              endtime=B_endtime, exchange=B_exchange, position=situation['position'][0]).close_down()
    situation = pd.DataFrame({'udo': 'out', 'position': 0}, pd.Index(range(1)))
    situation.to_csv(r'C:\Users\17720\Desktop\Python\Tiger\API\basic_api\situation', index=False)
    time.sleep(2)
    print('Rest time...')
    time.sleep(2)
    print('Waiting for start...')


while True:
    t = pd.datetime.now()
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    A50_s1 = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 9, 3)
    A50_e1 = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 11, 27)
    A50_s2 = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 13, 3)
    A50_e2 = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 14, 57)
    MES_s = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 15, 30)
    MES_e = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 3, 57)
    situation = pd.read_csv(r'C:\Users\17720\Desktop\Python\Tiger\API\basic_api\situation', encoding='gbk')
    if A50_s1 < t < A50_e1 or A50_s2 < t < A50_e2:
        trade_b()
    elif A50_e1 < t < A50_s2 or A50_e2 < t < MES_s:
        close_b()
    elif t >= MES_s or t < MES_e:
        trade_a()
    elif MES_e < t < A50_s1:
        close_a()
