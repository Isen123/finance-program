import os
import ssl
from urllib import request

host = 'https://stockdata.market.alicloudapi.com'
path = '/us/kline'
method = 'GET'
appcode = os.getenv("API_APPCODE")
querys = 'symbol=QQQ&type=5&limit=20000&code=2'
bodys = {}
url = host + path + '?' + querys

url_req = request.Request(url)
url_req.add_header('Authorization', 'APPCODE ' + appcode)
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
response = request.urlopen(url_req, context=ctx)
content = response.read()
# content = str(content)

print(content)
