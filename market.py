#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
市场数据获取模块
"""

import logging
from xtquant import xtdata

logger = logging.getLogger(__name__)

class Market:
    """市场数据获取类"""
    
    def __init__(self):
        """初始化市场数据模块"""
        logger.info("初始化市场数据模块")
        # 初始化xtquant
        try:
            xtdata.init()
            logger.info("xtquant初始化成功")
        except Exception as e:
            logger.error(f"xtquant初始化失败: {e}")
    
    def get_kline(self, stock_code, period='1d', count=100):
        """
        获取K线数据
        :param stock_code: 股票代码
        :param period: 周期，默认为日线
        :param count: 数据条数
        :return: K线数据
        """
        try:
            data = xtdata.get_market_data(
                stock_code=[stock_code],
                period=period,
                count=count
            )
            logger.info(f"获取{stock_code}的K线数据成功")
            return data
        except Exception as e:
            logger.error(f"获取K线数据失败: {e}")
            return None
    
    def get_current_price(self, stock_code):
        """
        获取当前价格
        :param stock_code: 股票代码
        :return: 当前价格
        """
        try:
            data = xtdata.get_market_data(
                stock_code=[stock_code],
                period='1d',
                count=1
            )
            if data is not None and not data.empty:
                price = data['close'].iloc[-1]
                logger.info(f"获取{stock_code}的当前价格: {price}")
                return price
            return None
        except Exception as e:
            logger.error(f"获取当前价格失败: {e}")
            return None
    
    def get_stock_info(self, stock_code):
        """
        获取股票信息
        :param stock_code: 股票代码
        :return: 股票信息
        """
        try:
            info = xtdata.get_instrument_detail(stock_code)
            logger.info(f"获取{stock_code}的股票信息成功")
            return info
        except Exception as e:
            logger.error(f"获取股票信息失败: {e}")
            return None
