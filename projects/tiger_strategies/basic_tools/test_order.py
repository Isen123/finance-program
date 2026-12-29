from order_option import option_market_order

account = 20200114180859493

price = 2300
symbol = 'GBP'
multiplier = 62500
endtime = 20210315
exchange = 'GLOBEX'

'''
注意：order test不会更改situation文件
'''
# # circulation 0
# basic_order(account=account, symbol=symbol, action='BUY', number=2,
#             multiplier=multiplier, endtime=endtime, exchange=exchange)

# # circulation 2
# Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
#       endtime=endtime, exchange=exchange, position=0).up_in()
# time.sleep(2)
# Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
#       endtime=endtime, exchange=exchange, position=2).up_to_down()
# time.sleep(2)
# Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
#       endtime=endtime, exchange=exchange, position=2).close_down()
# time.sleep(2)
# Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
#       endtime=endtime, exchange=exchange, position=0).down_in()
# time.sleep(2)
# Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
#       endtime=endtime, exchange=exchange, position=2).down_to_up()
# time.sleep(2)
# Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
#       endtime=endtime, exchange=exchange, position=2).close_up()
# time.sleep(2)

# # circulation 3
# Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
#       endtime=endtime, exchange=exchange, position=0).up_in()
# while True:
#     time.sleep(2)
#     Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
#           endtime=endtime, exchange=exchange, position=2).up_to_down()
#     time.sleep(2)
#     Order(account=account, price=price, symbol=symbol, multiplier=multiplier,
#           endtime=endtime, exchange=exchange, position=2).down_to_up()


# 期权实验#########################################
objects = 'AAPL  210226P00120000'
action = 'BUY'
number = 1
option_market_order(objects, account, action, number)
