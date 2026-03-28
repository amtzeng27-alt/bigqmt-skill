# coding: gbk

"""
BigQMT strategy template
- 所有状态放全局对象
- 所有下单经 place_order 封装
"""

import datetime as dt


# =========================
# 配置区
# =========================
STRATEGY_NAME = "ma_cross"
ACCOUNT_ID = "test"
ACCOUNT_TYPE = "stock"
SYMBOL = "000001.SZ"
BAR_PERIOD = "1d"
BUY_OP_TYPE = 23
SELL_OP_TYPE = 24
ORDER_TYPE = 1101
PRICE_TYPE = 5
PRICE = -1
QUICKTRADE = 0
LOT_SIZE = 100
MAX_POSITION_BUDGET = 200000


class G:
    pass


g = G()


def now_str():
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log(level, symbol, message):
    print(f"[{now_str()}][{level}][{STRATEGY_NAME}][{symbol}] {message}")


def round_lot(vol, lot=LOT_SIZE):
    return int(vol / lot) * lot


def get_account_obj(acct, acct_type):
    rows = get_trade_detail_data(acct, acct_type, "account")
    return rows[0] if rows else None


def get_positions(acct, acct_type):
    rows = get_trade_detail_data(acct, acct_type, "position")
    return rows if rows else []


def is_trade_time():
    hhmmss = dt.datetime.now().strftime("%H%M%S")
    return ("093000" <= hhmmss <= "113000") or ("130000" <= hhmmss <= "150000")


def place_order(C, op_type, stock, volume, reason):
    if volume <= 0:
        return False

    if not is_trade_time():
        log("WARN", stock, f"skip out_of_trade_time reason={reason}")
        return False

    remark = f"{op_type}_{stock}_{C.barpos}_{reason}"
    dedup_key = (stock, op_type, remark)
    if dedup_key in g.sent_keys:
        log("WARN", stock, f"skip duplicate_order remark={remark}")
        return False

    passorder(op_type, ORDER_TYPE, g.account_id, stock, PRICE_TYPE, PRICE, volume, STRATEGY_NAME, QUICKTRADE, remark, C)
    g.sent_keys.add(dedup_key)
    log("INFO", stock, f"order_sent op={op_type} vol={volume} remark={remark}")
    return True


def load_close_series(C, stock, period, count):
    data = C.get_market_data_ex(["close"], [stock], period=period, count=count, subscribe=False)
    if stock not in data:
        return []
    return list(data[stock].iloc[:, 0])


def init(C):
    g.account_id = ACCOUNT_ID
    g.account_type = ACCOUNT_TYPE
    g.stock = SYMBOL
    g.sent_keys = set()
    log("INFO", g.stock, f"init account={g.account_id}/{g.account_type}")


def after_init(C):
    # 预留给只适合在after_init调用的API
    pass


def handlebar(C):
    if not C.is_last_bar():
        return

    account = get_account_obj(g.account_id, g.account_type)
    if account is None:
        log("ERROR", g.stock, "account_unavailable")
        return

    close_list = load_close_series(C, g.stock, BAR_PERIOD, 25)
    if len(close_list) < 21:
        log("WARN", g.stock, "insufficient_bars")
        return

    ma5 = sum(close_list[-5:]) / 5
    ma20 = sum(close_list[-20:]) / 20

    if ma5 > ma20:
        cash = int(getattr(account, "m_dAvailable", 0))
        budget = min(cash, MAX_POSITION_BUDGET)
        vol = round_lot(budget / close_list[-1])
        place_order(C, BUY_OP_TYPE, g.stock, vol, "golden_cross")
    else:
        positions = get_positions(g.account_id, g.account_type)
        pos_map = {}
        for p in positions:
            code = getattr(p, "m_strInstrumentID", "")
            vol = int(getattr(p, "m_nCanUseVolume", 0))
            pos_map[code] = vol

        hold = pos_map.get(g.stock, 0)
        if hold > 0:
            place_order(C, SELL_OP_TYPE, g.stock, hold, "dead_cross")


def stop(C):
    log("INFO", g.stock, "stop")
