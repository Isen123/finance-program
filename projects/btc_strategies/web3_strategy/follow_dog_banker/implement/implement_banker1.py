import time
import pandas as pd
import requests
import urllib3
import winsound
from DrissionPage import ChromiumOptions, WebPage
from send_corpWechat_message import send_corpWechat_message
import datetime

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 3)


def get_address_list():
    while True:
        try:
            url = (r'https://gmgn.ai/api/v1/wallet_holdings/sol/8hfYZfRKwvHW46eB3SKkMWsTYzE2oLfYnxWTuiEvbgDR?limit=50&'
                   r'orderby=last_active_timestamp&direction=desc&showsmall=true&sellout=true&hide_abnormal=false')
            # 配置对象
            co = ChromiumOptions()
            co.auto_port()
            co.set_paths(browser_path='C:\Program Files\Google\Chrome\Application\chrome.exe')
            co.set_user_agent(r'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, lik'
                              r'e Gecko) Chrome/131.0.0.0 Safari/537.36')
            co.headless(True)
            # 创建对象
            browser = WebPage('d', chromium_options=co)
            browser.get(url, retry=2)
            # 定位点击过验
            time.sleep(5)
            print('\n点击验证获取币表................................................'
                  '...................................................................')
            browser.actions.move_to((90, 290)).click()
            # 获取文本
            time.sleep(2)
            data = browser.html
            browser.quit()
            #整理
            # 整理
            create_list = []
            data = data.split('"holdings":')[1].split(',"next"')[0]
            data = data.replace('true', '"true"')
            data = data.replace('null', '"null"')
            data = data.replace('false', '"false"')
            data = eval(data)
            # print(new_coin_1h)
            for i in range(0, len(data)):
                one_coin_list = []
                # 添加地址
                address = data[i]['token']['address']
                one_coin_list.append(address)
                # 添加名字
                symbol = data[i]['token']['symbol']
                one_coin_list.append(symbol)
                # 添加总利润
                total_profit = data[i]['total_profit']
                one_coin_list.append(round(float(total_profit), 2))
                # 汇总列表
                create_list.append(one_coin_list)
            # print(create_list)
            df = pd.DataFrame(create_list)
            # print(df)
            return df
        except:
            time.sleep(1)
            # 打印错误
            # traceback.print_exc()
            print('retry address list********************************************************************'
                  '**************************************************************************')


def get_coin_ID_message(coin_address):
    while True:
        try:
            # 获取coin爬虫前置信息
            headers = {
                'User-Agent': 'Mozilla/5.0',
            }
            message_url = (r'https://api.coinmarketcap.com/dexer/v3/dexer/search/main-site?'
                           r'keyword={}&all=false'.format(coin_address))
            message = requests.get(message_url, headers=headers, verify=False).json()
            message = message['new_coin_1h']['pairs']
            df_message = pd.DataFrame(message)
            # print(df_message)
            return df_message
        except:
            time.sleep(1)
            #打印错误
            # traceback.print_exc()
            print('retry message********************************************************************'
                  '**************************************************************************')


def get_one_coin_part(platformId, poolId, endT):
    headers = {
        'User-Agent': 'Mozilla/5.0',
    }
    while True:
        try:
            # 获取coin方案一
            url = (r'https://api.coinmarketcap.com/kline/v3/k-line/candles/{}/{}?reverse-order=false&'
                   r'usd=true&pm=p&type=1m&to={}000&countBack=10000'.format(platformId, poolId, endT))
            data = requests.get(url, headers=headers, verify=False).json()
            data = data['new_coin_1h']
            df = pd.DataFrame(data)
            # print(new_coin_1h)
            if df.empty:
                # print('df为空......获取结束......')
                break
            # 获取coin方案二
            if df.loc[0, 'close'] > 100:
                url = (r'https://api.coinmarketcap.com/kline/v3/k-line/candles/{}/{}?reverse-order=true&'
                       r'usd=true&pm=p&type=1m&to={}000&countBack=10000'.format(platformId, poolId, endT))
                data = requests.get(url, headers=headers, verify=False).json()
                data = data['new_coin_1h']
                df = pd.DataFrame(data)
                if df.empty:
                    # print('df为空......获取结束......')
                    break
            # 整理df,将时间戳转化为时间格式
            newTimeList0 = []
            for index, row in df.iterrows():
                timeStamp = int(str(row['time'])[:10])
                # print(timeStamp)
                timeArray = time.localtime(timeStamp)
                otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
                newTimeList0.append(otherStyleTime)
            # 将时间列表融合进dataframe
            df_newTime = pd.DataFrame(newTimeList0)
            df = pd.concat([df, df_newTime], axis=1)
            del df['time']
            df.rename(columns={0: 'time'}, inplace=True)
            # 删除无关变量
            del df['strTime']
            break
        except:
            time.sleep(1)
            #打印错误
            # traceback.print_exc()
            print('retry coin_part********************************************************************'
                  '**************************************************************************')
    # print(df)
    return df


def get_one_coin(coin_address):
    df_message = get_coin_ID_message(coin_address)
    for index, row in df_message.iterrows():
        spider_fragment_num = -1
        df = pd.DataFrame()
        endT = 3000000000
        platformId = row['platformId']
        poolId = row['poolId']
        coin_name = row['baseTokenSymbol']
        # print(platformId,poolId,endT)
        while True:
            spider_fragment_num += 1
            df_part = get_one_coin_part(platformId, poolId, endT)
            # print(df_part)
            if df_part.empty:
                break
            df_part_open = df_part.loc[0, 'time']
            endT = time.strptime(df_part_open, "%Y-%m-%d %H:%M:%S")
            endT = int(time.mktime(endT))
            # print(df_part)
            # print(len(df_part))
            # print(df_part_open)
            df = df_part._append(df, ignore_index=True)
        df['cum vol'] = df['volume'].cumsum()
        # print(df)
        if df.loc[len(df) - 1, 'cum vol'] > 10000:
            print('{}-{}交易量{} 合格！ 片段={}'.format(platformId, poolId, int(df.loc[len(df) - 1, 'cum vol']),
                                                       spider_fragment_num))
            df['name'] = coin_name
            df['address'] = coin_address
            # print(df)
            return df
        else:
            print('{}-{}交易量{} 不合格！ 片段={}'.format(platformId, poolId, int(df.loc[len(df) - 1, 'cum vol']),
                                                         spider_fragment_num))


def beep_and_wechat(frequency, time_long, beep_num):
    while beep_num != 0:
        winsound.Beep(frequency, time_long)
        send_corpWechat_message('attention banker1')
        beep_num -= 1


def appear_monitor():
    #识别伪币与结束币，正确交易币进入下一段监控
    df = 0
    df_address_list = get_address_list()
    #排除伪币，筛选出最近一个交易的真币
    for index, row in df_address_list.iterrows():
        new_coin_address = row[0]
        df = get_one_coin(new_coin_address)
        # print(df)
        if df is not None:
            break
    # print(df)
    address = df.loc[0, 'address']
    name = df.loc[0, 'name']
    print('最近交易的真币: {} ------ {}'.format(name, address))
    return address


def single_monitor(address, limitT, limitR):
    while True:
        time.sleep(1)
        df = get_one_coin(address)
        # print(df)
        df['time'] = pd.to_datetime(df['time'])
        duration = len(df)
        rate_now = df.iloc[-1]['close'] / df.loc[1, 'close']
        print('开始时间{} 现在时间{}'.format(df.loc[0, 'time'], datetime.datetime.now()))
        print('{}分钟 收益{}'.format(duration, rate_now))
        if 0.1 < rate_now <= limitR:
            if duration >= limitT:
                print('buy!!!!!!!!!')
                beep_and_wechat(2500, 900, 1000)
                break
        elif rate_now > limitR or rate_now < 0.1:
            print('end!!!!!!!!!!')
            break


def monitor(limitT, limitR):
    while True:
        address = appear_monitor()
        # print(address)
        single_monitor(address, limitT, limitR)


def fast_test_rate(coin_address, limitT):
    df_message = get_coin_ID_message(coin_address)
    for index, row in df_message.iterrows():
        spider_fragment_num = -1
        df = pd.DataFrame()
        endT = 3000000000
        platformId = row['platformId']
        poolId = row['poolId']
        coin_name = row['baseTokenSymbol']
        # print(platformId,poolId,endT)
        df = get_one_coin_part(platformId, poolId, endT)
        print(df)
        #测算现在收益率
        df['time'] = pd.to_datetime(df['time'])
        duration = len(df)
        rate_now = df.iloc[-1]['close'] / df.loc[1, 'close']
        print('now {}分钟 收益{}'.format(duration, rate_now))
        #测算目标时间收益
        rate_goal = df.iloc[limitT]['close'] / df.loc[1, 'close']
        print('goal {}分钟 收益{}'.format(limitT, rate_goal))


if __name__ == '__main__':
    # get_address_list()
    # get_one_coin('8jRJM7tQrPPitnAUndvDfCdPc71Lm39yeJHT9R1U7XJZ')
    # appear_monitor()
    # single_monitor('4kj5h5p9knkxCjhdBPcSmq6vw4vrap7YTHgcLz3H72VY')
    # get_one_coin('2Y5xbfVZkBxBgSCUfMeNbhEpN9GGDEijHYNqF3WudoH3')
    # beep_and_wechat(2500, 900, 1000)
    monitor(52, 1.45)  #55,1.45
    # fast_test_rate('2Y5xbfVZkBxBgSCUfMeNbhEpN9GGDEijHYNqF3WudoH3', 55)
