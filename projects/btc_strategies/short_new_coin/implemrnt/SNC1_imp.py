import os
import pandas as pd
import urllib3
import okx.Account as Account
import okx.Trade as Trade
from SNC1_sig import analyse_all_swap
from dateutil.relativedelta import relativedelta
import time
import datetime
import traceback

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 500)

'''
1.建仓：接收做空swap列表，遍历检测是否未持仓swap，未持仓则在规定时间内建仓,根据资金费判断是否提前开仓
2.平仓：接收平仓swap列表，检测持仓状况，在规定时间内平仓

说明:
1.当检测的合约均为未到期合约时会报错，应保证cheekNum_std>未到期数+1
2.应定期更新authorization
3.盘前合约应加入pre_trade文件声明
4.较长时间未转正的盘前合约应加入addMonitorList_std，以便减少cheekNum_std
'''


def initialize_API(flag):
    while True:
        try:
            """API 初始化"""
            passphrase = os.getenv("API_PASSPHRASE")
            if flag == "0":
                apikey = os.getenv("API_KEY")
                secretkey = os.getenv("API_SECRET")
            else:
                apikey = os.getenv("API_KEY")
                secretkey = os.getenv("API_SECRET")
            accountAPI = Account.AccountAPI(apikey, secretkey, passphrase, False, flag)
            tradeAPI = Trade.TradeAPI(apikey, secretkey, passphrase, False, flag)
            print('{} 成功进行初始化 {} {}'.format(datetime.datetime.now(), accountAPI, tradeAPI))
            return accountAPI, tradeAPI
        except:
            time.sleep(1)
            #打印错误
            traceback.print_exc()
            print('retry initialize_API................................')


def calculate_open_money(accountAPI):
    while True:
        try:
            # 查看账户余额
            result = accountAPI.get_account_balance()['data'][0]['details']
            # print(result)
            df = pd.DataFrame(result)
            # print(df)
            eq = float(df[df['ccy'] == 'USDT']['eq'].iloc[0])
            availEq = float(df[df['ccy'] == 'USDT']['availEq'].iloc[0])
            return round(eq, 4), round(availEq, 4)
        except:
            time.sleep(1)
            #打印错误
            traceback.print_exc()
            print('retry calculate_open_money................................')


def cheek_time(nowT, delayT, cheekNum, addMonitorList):
    df = analyse_all_swap(cheekNum, Authorization_std,addMonitorList)
    for index, row in df.iterrows():
        if row['shortT'] - relativedelta(days=1) < nowT < row['shortT'] + relativedelta(minutes=delayT):
            df.loc[index, 'cheekT'] = 'mayBuild'
        elif row['shortT'] + relativedelta(minutes=delayT) < nowT:
            df.loc[index, 'cheekT'] = 'mayClose'
    # print(df)
    return df


def cheek_pos(df, accountAPI):
    while True:
        try:
            result = accountAPI.get_positions()['data']
            # print(result)
            # df['pos']=None
            dfPos = pd.DataFrame(result)
            #若result非空，则有持仓
            if result:
                # print(dfPos)
                dfPos = dfPos[['instId', 'margin', 'upl', 'lever', 'pos']]
                dfPos.rename(columns={'instId': 'name', 'lever': 'lev'}, inplace=True)
                # print(dfPos)
                dfPos['upl'] = pd.to_numeric(dfPos['upl'])
                dfPos['margin'] = pd.to_numeric(dfPos['margin'])
                df = pd.merge(df, dfPos, how='left', on='name')  #合并原df和持仓df
            else:
                df['pos'] = 0
            #处理df，pos>0代表持有多单，pos为<0代表持有空单,pos为NAN代表无持仓
            # print(df)
            for index, row in df.iterrows():
                hold_pos=float(row['pos'])
                if hold_pos >0:
                    df.loc[index, 'cheekPos'] = 'long'
                elif row['cheekT'] == 'mayBuild':
                    if hold_pos <0:
                        df.loc[index, 'cheekPos'] = 'built'
                    else:
                        if row['goalDayAmt'] > 70000000:
                            df.loc[index, 'cheekPos'] = 'building'
                        else:
                            df.loc[index, 'cheekPos'] = 'waitAmt'
                elif row['cheekT'] == 'mayClose':
                    if hold_pos <0:
                        df.loc[index, 'cheekPos'] = 'closing'
                    else:
                        df.loc[index, 'cheekPos'] = 'closed'
            # print(df)
            return df
        except:
            time.sleep(1)
            #打印错误
            traceback.print_exc()
            print('retry cheek_pos................................')


def build_pos(name, position, level, eq, availEq, accountAPI, tradeAPI):
    while True:
        try:
            accountAPI.set_leverage(instId=name, lever=level, mgnMode="isolated")  #设置杠杆
            swapMessage = accountAPI.get_instruments(instType="SWAP", instId=name)['data'][0]  #获取合约基本信息
            minSz = eval(swapMessage['minSz'])  #最小交易单位
            # swapFaceValue=swapMessage['ctVal']#合约面值
            # print(swapMessage)
            # print(minSz,swapFaceValue)
            realMaxOrderNum = eval(accountAPI.get_max_order_size(instId=name, tdMode="isolated")['data'][0]['maxSell'])
            theoryMaxOrderNum = realMaxOrderNum * eq / availEq
            # print(realMaxOrderNum,theoryMaxOrderNum)
            goalOrderNum = theoryMaxOrderNum * position
            if goalOrderNum * 0.7 < realMaxOrderNum:
                # print('{}建仓！'.format(name))
                #将下单数量转化为规定小数位
                orderNum = int(min(goalOrderNum, realMaxOrderNum) * 0.99 * (1 / minSz)) / (1 / minSz)
                # print(orderNum)
                #下单
                result = tradeAPI.place_order(
                    instId=name,
                    tdMode="isolated",
                    side="sell",
                    ordType="market",
                    sz=orderNum)
                print(result)
            else:
                print('资金不足，{}不予建仓！'.format(name))
            break
        except:
            time.sleep(1)
            #打印错误
            # traceback.print_exc()
            print('retry build................................')


def close_pos(name, tradeAPI):
    while True:
        try:
            result = tradeAPI.close_positions(instId=name, mgnMode="isolated")
            print(result)
            break
        except:
            time.sleep(1)
            #打印错误
            # traceback.print_exc()
            print('retry close................................')


def implement_once(position, lever, nowT, delayT, cheekNum, accountAPI, tradeAPI, addMonitorList):
    global runNum_std, lastT_std
    #获取基本信息
    eq, availEq = calculate_open_money(accountAPI)
    dfCheekT = cheek_time(nowT, delayT, cheekNum, addMonitorList)
    dfCheekPos = cheek_pos(dfCheekT, accountAPI)
    #打印时间信息
    operateT = str(nowT - program_openT_std).split('.')[0]
    AuthorizationT = str(nowT - AuthorizationNewT_std).split('.')[0]
    oneRoundT = (nowT - program_openT_std) / (runNum_std + 0.01)
    newRoundT = nowT - lastT_std
    print('\n现在时间：{}  授权时长：{}  运行时长：{}  循环次数：{}  单轮均时：{}  本轮时长：{}'.format(
        str(nowT).split('.')[0], AuthorizationT, operateT, runNum_std, oneRoundT, newRoundT))
    runNum_std += 1
    lastT_std = nowT
    #打印资金信息
    print('流动资金/总资金 = {} / {} = {}%'.format(availEq, eq, round(100 * availEq / eq, 3)))
    #打印df
    print(dfCheekPos)
    #根据df计算执行操作
    for index, row in dfCheekPos.iterrows():
        name = row['name']
        if row['cheekPos'] == 'closing':
            closeT = row['stopShortT'] - relativedelta(minutes=7)
            print('{}预计平仓时点：{}'.format(name, closeT))
            if nowT >= closeT:
                print('{}执行清仓！！！'.format(name))
                close_pos(name, tradeAPI)
        elif row['cheekPos'] == 'building':
            if row['lastFund'] > 0.00005:
                buildT1 = row['shortT']
            else:
                buildT1 = row['shortT'] - relativedelta(minutes=3)
            buildT2 = row['shortT'] + relativedelta(minutes=delayT)
            print('{}预计建仓时点：{} to {}'.format(name, buildT1, buildT2))
            if buildT1 <= nowT < buildT2:
                print('{}执行建仓！！！'.format(name))
                build_pos(name, position, lever, eq, availEq, accountAPI, tradeAPI)


def implement_forever(position, lever, delayT, cheekNum, flag, addMonitorList):
    while True:
        accountAPI, tradeAPI = initialize_API(flag)
        for i in range(1000):
            nowT = datetime.datetime.now()
            # nowT = pd.to_datetime('2025-09-25 22:55:00')
            implement_once(position, lever, nowT, delayT, cheekNum, accountAPI, tradeAPI,addMonitorList)


if __name__ == '__main__':
    """恒定参数（直接引用）"""
    program_openT_std = datetime.datetime.now()
    runNum_std = 0
    lastT_std = datetime.datetime.now()
    AuthorizationNewT_std = pd.to_datetime('2025-10-06 22:00:00')
    Authorization_std = os.getenv("API_AUTHORIZATION", "")
    """可变参数（间接引用）"""
    flag_std = "0"  # 实盘:0 , 模拟盘:1 ******************************************************
    # nowT_std = pd.to_datetime('2025-09-26 00:11:00')
    position_std = 0.5
    level_std = 4
    dalayT_std = 10
    cheekNum_std = 3
    addMonitorList_std = []
    """函数调试"""
    # accountAPI_std, tradeAPI_std = initialize_API(flag_std)
    # print(calculate_open_money(accountAPI_std))
    # build_pos('BTC-USDT-SWAP', position_std, level_std,3000,1500,accountAPI_std,tradeAPI_std)
    # close_pos('BTC-USDT-SWAP',tradeAPI_std)
    # implement_once(position_std,level_std,program_openT_std,dalayT_std,cheekNum_std,accountAPI_std,
    #                tradeAPI_std,addMonitorList_std)
    implement_forever(position_std, level_std, dalayT_std, cheekNum_std,flag_std,addMonitorList_std)
