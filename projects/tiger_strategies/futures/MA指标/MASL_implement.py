import pandas as pd
from MASL.MASL_signal import sig
from invite_basic_api.order import Order
import time

pd.set_option('expand_frame_repr', False)

# 公共信息
MA_num = 27
my_account = 20200114180859493

# 两个交易标的的信息，每天要检查price和endtime
A_price = 1470
A_symbol = 'MES'
A_multiplier = 5
A_endtime = 20200619
A_exchange = 'GLOBEX'
A_name = 'CMEES'

B_price = 1045
B_symbol = 'CN'
B_multiplier = 1
B_endtime = 20200429
B_exchange = 'SGX'


def in_implement(account, price, symbol, multiplier, endtime, exchange, name):
    """穿过均线的入场执行逻辑"""
    global situation, in_sig
    test_time = 3
    test_pass_time = 3
    print('0. in sig:{}'.format(in_sig), '  udo:{}'.format(situation['udo'][0]), '  time:{}'.format(pd.datetime.now()))
    # 买入
    if in_sig == 'up in!':
        x = 0
        for i in range(1, test_time + 1):
            signal = sig(MA_num, name=name)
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

    # 卖出
    elif in_sig == 'down in!':
        x = 0
        for i in range(1, test_time + 1):
            signal = sig(MA_num, name=name)
            down_sig = str(signal[0])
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


def down_to_up_implement(account, price, symbol, multiplier, endtime, exchange, name):
    """穿过均线的反转执行逻辑"""
    global situation, change_sig
    test_time = 3
    test_pass_time = 3
    print('0. down to up sig:{}'.format(change_sig), '  udo:{}'.format(situation['udo'][0]),
          '  time:{}'.format(pd.datetime.now()))
    # 买入
    if change_sig == 'down to up!':
        x = 0
        for i in range(1, test_time + 1):
            signal = sig(MA_num, name=name)
            change_sig = str(signal[1])
            print('2.{}th time check down to up:'.format(i), change_sig)
            if change_sig == 'down to up!':
                x += 1
        print('2.down to up signal succeed {}/{}'.format(x, test_time))
        if x >= test_pass_time:
            print('3.we will down to up!')
            b = Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
                      endtime=endtime, exchange=exchange, position=situation['position'][0]).down_to_up()
            situation = pd.DataFrame({'udo': 'up', 'position': b}, pd.Index(range(1)))
            situation.to_csv(r'C:\Users\17720\Desktop\Python\Tiger\API\basic_api\situation', index=False)


def up_to_down_implement(account, price, symbol, multiplier, endtime, exchange, name):
    """穿过均线的反转执行逻辑"""
    global situation, change_sig
    test_time = 3
    test_pass_time = 3
    print('0. up to down sig:{}'.format(change_sig), '  udo:{}'.format(situation['udo'][0]),
          '  time:{}'.format(pd.datetime.now()))
    if change_sig == 'up to down!':
        x = 0
        for i in range(1, test_time + 1):
            signal = sig(MA_num, name=name)
            change_sig = str(signal[1])
            print('2.{}th time check up to down:'.format(i), change_sig)
            if change_sig == 'up to down!':
                x += 1
        print('2.up to down signal succeed {}/{}'.format(x, test_time))
        if x >= test_pass_time:
            print('3.we will up to down!')
            b = Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
                      endtime=endtime, exchange=exchange, position=situation['position'][0]).up_to_down()
            situation = pd.DataFrame({'udo': 'down', 'position': b}, pd.Index(range(1)))
            situation.to_csv(r'C:\Users\17720\Desktop\Python\Tiger\API\basic_api\situation', index=False)


def trade_a():
    global situation, in_sig, change_sig
    success = False
    while not success:
        try:
            signal = sig(MA_num, name=A_name)
            in_sig = str(signal[0])
            change_sig = str(signal[1])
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
    print('Waiting for start...')


while True:
    # t = pd.datetime.now()
    # year = int(str(t).split()[0].split('-')[0])
    # month = int(str(t).split()[0].split('-')[2])
    # day = int(str(t).split()[0].split('-')[2])
    # A50_s1 = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 9, 3)
    # A50_e1 = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 11, 27)
    # A50_s2 = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 13, 3)
    # A50_e2 = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 14, 57)
    # MES_s = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 15, 29)
    # MES_e = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 3, 57)
    situation = pd.read_csv(r'C:\Users\17720\Desktop\Python\Tiger\API\basic_api\situation', encoding='gbk')
    # if A50_s1 < t < A50_e1 or A50_s2 < t < A50_e2:
    #     trade_b()
    # elif A50_e1 < t < A50_s2 or A50_e2 < t < MES_s:
    #     close_b()
    # elif t >= MES_s or t < MES_e:
    #     trade_a()
    # elif MES_e < t < A50_s1:
    #     close_a()
    if True:
        trade_a()
        time.sleep(180)
