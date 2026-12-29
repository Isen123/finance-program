# -*- coding: utf-8 -*-
"""
爬取 OKX 某个永续合约的全部历史 K 线，返回 DataFrame。

接口：GET https://www.okx.com/api/v5/market/history-candles
      instId=合约名称(如 BTC-USDT-SWAP), bar=单根K线时长, limit=300(实测单次上限300),
      after=上一页最老一根的时间戳(ms)，用于向前翻页
返回：DataFrame，索引为北京时间，列为 open/high/low/close/vol/volCcy/volCcyQuote/confirm，按时间升序
"""

import json
import time
import urllib.request

import pandas as pd

_VALID_BARS = {"1m", "3m", "5m", "15m", "30m", "1H", "2H", "4H", "6H", "12H",
               "1D", "2D", "3D", "1W", "1M", "3M", "1Y"}
_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept": "application/json",
    "Referer": "https://www.okx.com/zh-hans/markets/futures-swap/usdt-all",
}


def get_all_kline(name, bar, start=None, pause=0.15):
    """
    分页拉取全部历史 K 线。
      name : 合约名称，如 "BTC-USDT-SWAP"
      bar  : 单根K线时长，如 "1m"/"15m"/"1H"/"4H"/"1D"，也接受 1h/1d/1w
      start: 可选，只取该时间之后的K线（如 "2024-01-01" 或毫秒时间戳）
      pause: 每页之间的间隔秒数（history-candles 限频 20次/2s）
    """
    # ---------- 1. 参数校验 ----------
    b = bar.strip() if isinstance(bar, str) else str(bar)
    if len(b) >= 2:  # 兼容小写：1h->1H, 1d->1D, 1w->1W（m 仍是分钟，M 仍是月）
        b = b[:-1] + {"h": "H", "d": "D", "w": "W"}.get(b[-1], b[-1])
    if b not in _VALID_BARS:
        raise ValueError("不支持的 bar: %r，可选: %s" % (bar, sorted(_VALID_BARS)))
    start_ms = None
    if start is not None:
        start_ms = int(pd.Timestamp(start).timestamp() * 1000) if not isinstance(start, (int, float)) else int(start)

    # ---------- 2. 从最新往过去翻页 ----------
    url = ("https://www.okx.com/api/v5/market/history-candles"
           "?instId=%s&bar=%s&limit=300" % (name, b))
    rows, after = [], None
    while True:
        page_url = url + ("&after=%d" % after if after else "")
        # 单页请求（含限频/网络异常的退避重试）
        payload = None
        for i in range(5):
            try:
                try:
                    import requests
                    r = requests.get(page_url, headers=_HEADERS, timeout=20)
                    r.raise_for_status()
                    payload = r.json()
                except ImportError:
                    req = urllib.request.Request(page_url, headers=_HEADERS)
                    with urllib.request.urlopen(req, timeout=20) as r:
                        payload = json.loads(r.read().decode("utf-8"))
                if payload.get("code") == "0":
                    break
                # 50011 = 触发限频，等一会再试
                if payload.get("code") != "50011" and i == 4:
                    raise RuntimeError("OKX 返回错误: %s %s" % (payload.get("code"), payload.get("msg")))
            except Exception:
                if i == 4:
                    raise
            time.sleep(1 + i)
        if payload.get("code") != "0":
            raise RuntimeError("OKX 返回错误: %s %s" % (payload.get("code"), payload.get("msg")))

        data = payload.get("data") or []
        if not data:
            break
        rows.extend(data)

        oldest = int(data[-1][0])          # 本页最老一根的时间戳
        if start_ms is not None and oldest <= start_ms:
            break
        if after is not None and oldest >= after:   # 没有继续往前，防止死循环
            break
        after = oldest
        if len(data) < 300:                # 不足一页说明已到最早
            break
        time.sleep(pause)

    if not rows:
        raise RuntimeError("空数据，请检查合约名称是否正确: %s" % name)

    # ---------- 3. 构建 DataFrame（去重 + 升序） ----------
    cols = ["ts", "open", "high", "low", "close", "vol", "volCcy", "volCcyQuote", "confirm"]
    df = pd.DataFrame(rows, columns=cols).drop_duplicates(subset="ts")
    df["ts"] = pd.to_datetime(df["ts"].astype("int64"), unit="ms", utc=True).dt.tz_convert("Asia/Shanghai")
    for c in cols[1:8]:
        df[c] = df[c].astype(float)
    df["confirm"] = df["confirm"].astype(int)
    if start_ms is not None:
        df = df[df["ts"] >= pd.to_datetime(start_ms, unit="ms", utc=True).tz_convert("Asia/Shanghai")]
    df = df.sort_values("ts").set_index("ts")
    df.index.name = "time"
    return df


if __name__ == "__main__":
    t = time.time()
    df = get_all_kline("BTC-USDT-SWAP", "1D")
    print("共 %d 根，耗时 %.1fs" % (len(df), time.time() - t))
    print(df.head(3))
    print(df.tail(3))
