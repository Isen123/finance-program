from invite_basic_api.order import Order
from CCI.CCI_signal import sig
import pandas as pd
import time

pd.set_option('expand_frame_repr', False)

# 公共信息
MA_num = 14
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
    global situation, CCI, close, last_CCI
    success = False
    while not success:
        try:
            signal = sig(MA_num, '{}{}'.format(symbol, str(endtime)[2:6]))
            CCI = float(signal[0])
            last_CCI = float(signal[1])
            success = True
        except:
            pass
    print('0. CCI指标:', CCI, '  udo:', situation['udo'][0], '  time:', pd.datetime.now())
    # 买入
    if CCI > 105 > last_CCI:
        x = 0
        for i in range(1, 8):
            signal = sig(MA_num, '{}{}'.format(symbol, str(endtime)[2:6]))
            CCI = float(signal[0])
            print('2.{}th time check up in', '  CCI指标:', CCI)
            if CCI > 105:
                x += 1
        print('Up in signal succeed', x, 'times')
        if x >= 6:
            print('3.we will up in!')
            b = Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
                      endtime=endtime, exchange=exchange, position=situation['position'][0]).up_in()
            situation = pd.DataFrame({'udo': 'up', 'position': b}, pd.Index(range(1)))
            situation.to_csv(r'C:\Users\17720\Desktop\Python\Tiger\API\basic_api\situation', index=False)

    # 卖出
    elif CCI < -105 < last_CCI:
        x = 0
        for i in range(1, 8):
            signal = sig(MA_num, '{}{}'.format(symbol, str(endtime)[2:6]))
            CCI = float(signal[0])
            print('2.{}th time check down in', '  CCI指标:', CCI)
            if CCI < -105:
                x += 1
        print('Down in signal succeed', x, 'times')
        if x >= 6:
            print('3.we will down in!')
            b = Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
                      endtime=endtime, exchange=exchange, position=situation['position'][0]).down_in()
            situation = pd.DataFrame({'udo': 'down', 'position': b}, pd.Index(range(1)))
            situation.to_csv(r'C:\Users\17720\Desktop\Python\Tiger\API\basic_api\situation', index=False)


def out_implement(account, price, symbol, multiplier, endtime, exchange):
    """穿过均线的入场执行逻辑"""
    global situation, CCI
    success = False
    while not success:
        try:
            signal = sig(MA_num, '{}{}'.format(symbol, str(endtime)[2:6]))
            CCI = float(signal[0])
            success = True
        except:
            pass
    print('0. CCI指标:', CCI, '  udo:', situation['udo'][0], '  time:', pd.datetime.now())
    # 平仓
    if -100 < CCI < 100:
        x = 0
        for i in range(1, 8):
            signal = sig(MA_num, '{}{}'.format(symbol, str(endtime)[2:6]))
            CCI = float(signal[0])
            print('2.{}th time check out up'.format(i), '  CCI指标:', CCI)
            if -100 < CCI < 100:
                x += 1
        print('Out signal succeed', x, 'times')
        if x >= 6:
            if situation['udo'][0] == 'up':
                print('3.we will out up!')
                Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
                      endtime=endtime, exchange=exchange, position=situation['position'][0]).close_up()
                situation = pd.DataFrame({'udo': 'out', 'position': 0}, pd.Index(range(1)))
                situation.to_csv(r'C:\Users\17720\Desktop\Python\Tiger\API\basic_api\situation', index=False)
            if situation['udo'][0] == 'down':
                print('3.we will out down!')
                Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
                      endtime=endtime, exchange=exchange, position=situation['position'][0]).close_down()
                situation = pd.DataFrame({'udo': 'out', 'position': 0}, pd.Index(range(1)))
                situation.to_csv(r'C:\Users\17720\Desktop\Python\Tiger\API\basic_api\situation', index=False)


def trade_a():
    if situation['udo'][0] == 'out':
        in_implement(account=my_account, price=A_price, symbol=A_symbol,
                     multiplier=A_multiplier, endtime=A_endtime, exchange=A_exchange)
    elif situation['udo'][0] == 'up' or situation['udo'][0] == 'down':
        out_implement(account=my_account, price=A_price, symbol=A_symbol,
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
    elif situation['udo'][0] == 'up' or situation['udo'][0] == 'down':
        out_implement(account=my_account, price=B_price, symbol=B_symbol,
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
    MES_s = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 21, 33)
    MES_e = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 3, 57)
    situation = pd.read_csv(r'/basic_tools_FUTU/situation', encoding='gbk')
    if A50_s1 < t < A50_e1 or A50_s2 < t < A50_e2:
        trade_b()
    elif A50_e1 < t < A50_s2 or A50_e2 < t < MES_s:
        close_b()
    elif t >= MES_s or t < MES_e:
        trade_a()
    elif MES_e < t < A50_s1:
        close_a()
