from FFA_signal import signal
from FFA_order import shrink, expand
import pandas as pd
import datetime
from FFA_signal import get_basic_message

# 基础设置
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)

def time_monitor():
    t = pd.datetime.now()
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    open_time = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 17)
    today = datetime.datetime.now().weekday() + 1
    time_situation = 'yes'
    if today == 4:
        time_situation = 'no'
    if today == 5:
        if t < open_time:
            time_situation = 'no'
    return time_situation


def implement(message, id_pair, act=False):
    instid, once_num, expand_judge_rate, shrink_judge_rate, out_judge_rate = id_pair[0], id_pair[1], id_pair[2], \
                                                                             id_pair[3], id_pair[4]
    pos, contract_faceValue = get_basic_message(simulate_message, instid_pair)
    in_sig, out_sig, short_id, long_id, lever = signal(message, id_pair, pos, contract_faceValue, act)
    if in_sig == 'expand':
        while in_sig == 'expand':
            print('\n-------------↓ 扩张操作 ↓----------------')
            expand(simulate_message, instid_pair, short_id, long_id)
            print('-------------↑ 扩张操作 ↑----------------\n\n')
            pos -= once_num * 2
            print('############### 第{}轮中复测 ###########################'.format(check_time))
            in_sig, out_sig, short_id, long_id, lever = \
                signal(message, id_pair, pos, contract_faceValue, act)
    elif in_sig == 'shrink':
        while in_sig == 'shrink':
            print('\n-------------↓ 收缩操作 ↓----------------')
            shrink(simulate_message, instid_pair, short_id, long_id)
            print('-------------↑ 收缩操作 ↑----------------\n\n')
            pos += once_num * 2
            print('############### 第{}轮中复测 ###########################'.format(check_time))
            in_sig, out_sig, short_id, long_id, lever = \
                signal(message, id_pair, pos, contract_faceValue, act)
    elif out_sig == 'out expand':
        while out_sig == 'out expand':
            print('\n-------------↓ 平扩操作 ↓----------------')
            shrink(simulate_message, instid_pair, short_id, long_id)
            print('-------------↑ 平扩操作 ↑----------------\n\n')
            pos += once_num * 2
            print('############### 第{}轮中复测 ###########################'.format(check_time))
            in_sig, out_sig, short_id, long_id, lever = \
                signal(message, id_pair, pos, contract_faceValue, act)
    elif out_sig == 'out shrink':
        while out_sig == 'out shrink':
            print('\n-------------↓ 平收操作 ↓----------------')
            expand(simulate_message, instid_pair, short_id, long_id)
            print('-------------↑ 平收操作 ↑----------------\n\n')
            pos -= once_num * 2
            print('############### 第{}轮中复测 ###########################'.format(check_time))
            in_sig, out_sig, short_id, long_id, lever = \
                signal(message, id_pair, pos, contract_faceValue, act)


if __name__ == '__main__':
    simulate_message = ["5d831e32-0216-4f38-b8a9-53e7d96f4e40",
                        "1FD33590CCEF3490918FA7DFCD862D06", "lyr917314", False, '2']
    real_message = ["18f70283-982a-44a1-bd87-8e4b880707dd",
                    "59CFEFACFC8DF3D087D97018E64D3E64", "lyr917314", False, '0']
    # id名，单次买入量，expand率，shrink率，out利率
    instid_pair = ['BTC-USDT', 100,  -0.015, -0.005, -0.010]
    check_time = 0
    while True:
        check_time += 1
        print('###################### 第{}轮检测 ##############################################'.format(check_time))
        time_situation = time_monitor()
        if time_situation == 'yes':
            implement(simulate_message, instid_pair, act=True)
        else:
            print('休交期！')
