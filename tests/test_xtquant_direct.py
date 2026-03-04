#!/usr/bin/env python3
"""
直接使用xtquant库测试功能
包括：获取601899的近2年日K线、当前报价，获取40211126账户的当前状况、持仓，下单以36元购入601899 100股，下单以40元卖出601899 100股
"""
import sys
import os
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from xtquant import xtconstant
    from xtquant.xttrader import XtQuantTrader, XtQuantTraderCallback
    from xtquant.xttype import StockAccount
    from xtquant import xtdata
except ImportError as e:
    print(f"导入xtquant库失败: {e}")
    print("请确保已安装正确版本的xtquant库")
    sys.exit(1)

def test_xtquant_direct():
    """直接使用xtquant库测试各项功能"""
    account_id = "40211126"
    mini_qmt_path = ""  # 请根据实际情况设置mini qmt路径
    
    # 1. 初始化交易接口
    print("1. 初始化交易接口...")
    try:
        trader = XtQuantTrader(mini_qmt_path, account_id)
        trader.connect()
        print("交易接口连接成功")
    except Exception as e:
        print(f"交易接口连接失败: {e}")
        return
    
    # 2. 获取601899的近2年日K线
    print("\n2. 获取601899的近2年日K线...")
    try:
        # 2年约500个交易日
        klines = xtdata.get_market_data_ex(
            field_list=[],
            stock_list=["601899.SH"],
            period="1d",
            count=500
        )
        if "601899.SH" in klines:
            kline_data = klines["601899.SH"]
            print(f"获取到 {len(kline_data)} 条K线数据")
            print(f"最新K线: 日期={kline_data.index[-1]}, 开盘={kline_data['open'].iloc[-1]}, 最高={kline_data['high'].iloc[-1]}, 最低={kline_data['low'].iloc[-1]}, 收盘={kline_data['close'].iloc[-1]}")
        else:
            print("获取K线数据失败")
    except Exception as e:
        print(f"获取K线数据失败: {e}")
    
    # 3. 获取601899的当前报价
    print("\n3. 获取601899的当前报价...")
    try:
        quote = xtdata.get_full_tick(["601899.SH"])
        if quote and "601899.SH" in quote:
            tick = quote["601899.SH"]
            print(f"当前价格: {tick.lastPrice}")
            print(f"开盘价: {tick.open}")
            print(f"最高价: {tick.high}")
            print(f"最低价: {tick.low}")
            print(f"成交量: {tick.volume}")
        else:
            print("获取报价失败")
    except Exception as e:
        print(f"获取报价失败: {e}")
    
    # 4. 获取40211126账户的当前状况
    print("\n4. 获取40211126账户的当前状况...")
    try:
        account = trader.query_stock_asset(account_id)
        print(f"总资产: {account.total_asset}")
        print(f"可用资金: {account.cash}")
        print(f"市值: {account.market_value}")
    except Exception as e:
        print(f"获取账户状况失败: {e}")
    
    # 5. 获取40211126账户的持仓
    print("\n5. 获取40211126账户的持仓...")
    try:
        positions = trader.query_stock_positions(account_id)
        print(f"当前持仓数量: {len(positions)}")
        for pos in positions:
            print(f"股票代码: {pos.stock_code}, 持仓数量: {pos.volume}, 持仓成本: {pos.open_price}")
    except Exception as e:
        print(f"获取持仓失败: {e}")
    
    # 6. 下单以36元购入601899 100股
    print("\n6. 下单以36元购入601899 100股...")
    try:
        order_id = trader.order_stock(
            account_id,
            xtconstant.STOCK_BUY,
            "601899.SH",
            xtconstant.STOCK_LIMIT,
            100,
            36.0
        )
        print(f"买单下单成功，订单号: {order_id}")
    except Exception as e:
        print(f"买单下单失败: {e}")
    
    # 等待一下，确保订单有时间处理
    import time
    time.sleep(2)
    
    # 7. 下单以40元卖出601899 100股
    print("\n7. 下单以40元卖出601899 100股...")
    try:
        order_id = trader.order_stock(
            account_id,
            xtconstant.STOCK_SELL,
            "601899.SH",
            xtconstant.STOCK_LIMIT,
            100,
            40.0
        )
        print(f"卖单下单成功，订单号: {order_id}")
    except Exception as e:
        print(f"卖单下单失败: {e}")
    
    # 等待一下，然后查询订单状态
    time.sleep(2)
    print("\n8. 查询订单状态...")
    try:
        orders = trader.query_stock_orders(account_id)
        print(f"当前订单数量: {len(orders)}")
        for order in orders:
            status_map = {
                xtconstant.ORDER_SUBMITTED: "已提交",
                xtconstant.ORDER_PARTIAL: "部分成交",
                xtconstant.ORDER_FILLED: "全部成交",
                xtconstant.ORDER_CANCELLED: "已撤单",
                xtconstant.ORDER_REJECTED: "已拒绝",
            }
            status = status_map.get(order.order_status, "未知")
            direction = "买入" if order.order_type == 23 else "卖出"
            print(f"订单号: {order.order_id}, 股票: {order.stock_code}, 方向: {direction}, 价格: {order.price}, 数量: {order.order_volume}, 成交数量: {order.traded_volume}, 状态: {status}")
    except Exception as e:
        print(f"查询订单失败: {e}")
    
    # 断开连接
    print("\n9. 断开连接...")
    try:
        trader.disconnect()
        print("连接已断开")
    except Exception as e:
        print(f"断开连接失败: {e}")

if __name__ == "__main__":
    test_xtquant_direct()
