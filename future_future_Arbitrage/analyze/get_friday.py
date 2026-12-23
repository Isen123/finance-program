import pandas as pd
import datetime
import time


def friday_calculate(test_time):
    standard_test_time = datetime.datetime.strptime(test_time, '%Y-%m-%d')
    while True:
        standard_test_time = standard_test_time - datetime.timedelta(days=1)
        test_week = datetime.datetime.strptime(str(standard_test_time)[:10], "%Y-%m-%d").weekday()
        if test_week == 4:
            break
    delivery_day = str(standard_test_time - datetime.timedelta(days=14))[:10]
    return delivery_day


# 识别器
def delivery_time_recognizer(start_time, end_time):
    """
    提取季级交割时间
    """
    # 原始时间记录
    prime_start_time = start_time
    prime_end_time = end_time
    # print(prime_start_time, prime_end_time)
    # 开始时间处理
    start_time = start_time[:8]
    start_time = '{}01'.format(start_time)
    # 结束时间处理
    end_time = end_time[:10]
    end_year = int(end_time[:4])
    end_month = int(end_time[5:7])
    if end_month == 12:
        end_year += 1
        end_month = 1
    else:
        end_month += 1
    if end_month <= 9:
        end_month = '0{}'.format(end_month)
    end_time = '{}-{}-01'.format(end_year, end_month)
    # 提取时间段内所有交割日
    delivery_day_list = []
    test_time = start_time

    while True:
        # 若时间大于结束时间则停止
        t1 = time.strptime(test_time, '%Y-%m-%d')
        t2 = time.strptime(end_time, '%Y-%m-%d')
        if t1 > t2:
            break
        # 计算邻居交割日
        test_month = int(test_time[5:7])
        if test_month == 1 or test_month == 4 or test_month == 7 or test_month == 10:
            delivery_day = friday_calculate(test_time)
            delivery_day_list.append(delivery_day)
        # 加一月
        test_year = int(test_time[:4])
        if test_month == 12:
            test_year += 1
            test_month = 1
        else:
            test_month += 1
        if test_month <= 9:
            test_month = '0{}'.format(test_month)
        test_time = '{}-{}-01'.format(test_year, test_month)
    # 加4：00
    last_list = []
    for i in delivery_day_list:
        i = '{} 16:00:00'.format(i)
        last_list.append(i)
    print(last_list)
    # 去除时间段外的
    last_list2 = []
    for i in last_list:
        t0 = time.strptime(i, '%Y-%m-%d %H:%M:%S')
        t1 = time.strptime(prime_start_time, '%Y-%m-%d %H:%M:%S')
        t2 = time.strptime(prime_end_time, '%Y-%m-%d %H:%M:%S')
        if t1 < t0 < t2:
            last_list2.append(i)
        else:
            pass
    print(last_list2)
    return last_list2


def get_friday(start_time, end_time):
    """
    提取周级交割时间
    """
    # 原始时间记录
    prime_start_time = start_time
    prime_end_time = end_time
    # print(prime_start_time, prime_end_time)
    # 开始时间处理
    start_time = start_time[:8]
    start_time = '{}01'.format(start_time)
    # 结束时间处理
    end_time = end_time[:10]
    end_year = int(end_time[:4])
    end_month = int(end_time[5:7])
    if end_month == 12:
        end_year += 1
        end_month = 1
    else:
        end_month += 1
    if end_month <= 9:
        end_month = '0{}'.format(end_month)
    end_time = '{}-{}-01'.format(end_year, end_month)
    # 提取时间段内所有周级交割日
    friday_list = []
    test_time = start_time

    while True:
        # 若时间大于结束时间则停止
        t1 = time.strptime(test_time, '%Y-%m-%d')
        t2 = time.strptime(end_time, '%Y-%m-%d')
        if t1 > t2:
            break
        # 提取周五
        weekday = datetime.datetime.strptime(test_time, "%Y-%m-%d").weekday() + 1
        if weekday == 5:
            friday_list.append(test_time)
        # 加一天
        test_time = datetime.datetime.strptime(test_time, '%Y-%m-%d')
        test_time = test_time + datetime.timedelta(days=1)
        test_time = str(test_time)[:10]
    print(friday_list)
    # 加4：00
    last_list = []
    for i in friday_list:
        i = '{} 16:00:00'.format(i)
        last_list.append(i)
    # print(last_list)
    # 去除时间段外的
    last_list2 = []
    for i in last_list:
        t0 = time.strptime(i, '%Y-%m-%d %H:%M:%S')
        t1 = time.strptime(prime_start_time, '%Y-%m-%d %H:%M:%S')
        t2 = time.strptime(prime_end_time, '%Y-%m-%d %H:%M:%S')
        if t1 < t0 < t2:
            last_list2.append(i)
        else:
            pass
    # print(last_list2)
    return last_list2


if __name__ == '__main__':
    # get_friday('2022-02-25 02:00:00', '2022-06-05 00:00:00')
    delivery_time_recognizer('2020-10-11 00:00:00', '2022-06-02 12:00:00')
