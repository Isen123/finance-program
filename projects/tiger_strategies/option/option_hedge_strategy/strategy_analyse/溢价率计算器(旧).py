import pandas as pd
from spider_singleOption_list import get_option_list
from spider_singleStock_dayKline import get_singleStock_dayKline
from tidy_oneDay_buyWay import the_endDay, the_headerMessages, the_endHour
import datetime
import time
import os

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def cal_premium(stock, endDay, headerMessages, endHour):
    df = get_singleStock_dayKline(stock)
    openPrice = df.iloc[-1]['open']
    lastPrince = df.iloc[-1]['close']
    option_list = get_option_list(stock, endDay, headerMessages, endHour)
    for index, row in option_list.iterrows():
        if row['strike'] > openPrice:
            Close_index = index
            break
    OpenCall_p2 = option_list.loc[Close_index + 1, 'strike']
    OpenCall_p3 = option_list.loc[Close_index + 2, 'strike']
    OpenCall_p2_price = option_list.loc[Close_index + 1, 'c_latestPrice']
    OpenCall_p3_price = option_list.loc[Close_index + 2, 'c_latestPrice']

    premiumRate2 = round((OpenCall_p2 + OpenCall_p2_price - lastPrince) / lastPrince, 5)
    premiumRate3 = round((OpenCall_p3 + OpenCall_p3_price - lastPrince) / lastPrince, 5)
    print('{} p2行权{} 权力金{} 溢价率{}'.format(stock, OpenCall_p2, OpenCall_p2_price, premiumRate2))
    print('{} p3行权{} 权力金{} 溢价率{}'.format(stock, OpenCall_p3, OpenCall_p3_price, premiumRate3))
    premiumRate = ((openPrice + 2 - OpenCall_p2) * premiumRate3 + (OpenCall_p3 - openPrice - 2) * premiumRate2) / (
            OpenCall_p3 - OpenCall_p2)
    premiumRate = round(premiumRate, 5)
    print('{} 最终加权溢价率{}'.format(stock, premiumRate))
    return premiumRate


def cir(endDay, headerMessages, endHour):
    nowDay = str(pd.datetime.now()).split()[0]
    nowDay_weekdays = datetime.date(int(nowDay[:4]), int(nowDay[5:7]), int(nowDay[8:])).weekday() + 1
    if nowDay_weekdays == 4 or nowDay_weekdays == 5 or nowDay_weekdays == 6 or nowDay_weekdays == 7:
        allBuyWay_stock_list = ['QQQ', 'SPY', 'AAPL', 'TSLA']
    else:
        allBuyWay_stock_list = ['QQQ', 'SPY']
    preList = []
    for stock in allBuyWay_stock_list:
        premiumRate = cal_premium(stock, endDay, headerMessages, endHour)
        preList.append(premiumRate)
    data = {'name': allBuyWay_stock_list, 'premiumRate': preList}
    df = pd.DataFrame(data)
    print(df)
    t = pd.datetime.now()
    t = str(t)
    t = t.replace(':', '-')[8:19]
    # 创建文件夹
    way = r'C:\Users\17720\Desktop\python\financial engineer\Tiger\option_strategies\op' \
          r'tion_hedge_strategy\strategy_analyse\premium_rate\{}\{}'.format(year, month)
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{}'.format(way, t), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    # cal_premium('QQQ', the_endDay, the_headerMessages, the_endHour)
    t = pd.datetime.now()
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    startTime = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), the_endHour + 17,
                            30)
    # startTime = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), the_endHour + 10, 18)
    # 实验
    # cir(the_endDay, the_headerMessages, the_endHour)
    # 实操
    while True:
        t = pd.datetime.now()
        if str(t)[:16] == str(startTime)[:16]:
            cir(the_endDay, the_headerMessages, the_endHour)
            print('今开买a收集完成！\n')
            time.sleep(3)
            cir(the_endDay, the_headerMessages, the_endHour)
            print('今开买b收集完成！\n')
            time.sleep(180)
            cir(the_endDay, the_headerMessages, the_endHour)
            print('今开买c收集完成！\n')
            break
        else:
            time.sleep(0.3)
            print('now is {}, waiting to {} ...'.format(str(t)[:19], startTime))
