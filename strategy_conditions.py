#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
交易策略条件模块
"""

import numpy as np

class StrategyConditions:
    """交易策略条件基类"""
    
    def check_buy_condition(self, stock_code, data):
        """
        检查买入条件
        :param stock_code: 股票代码
        :param data: 市场数据
        :return: 是否满足买入条件
        """
        pass
    
    def check_sell_condition(self, stock_code, data, position):
        """
        检查卖出条件
        :param stock_code: 股票代码
        :param data: 市场数据
        :param position: 持仓信息
        :return: 是否满足卖出条件
        """
        pass

class TurtleConditions(StrategyConditions):
    """海龟策略条件类"""
    
    def __init__(self, breakout_period=20, stop_loss_period=10):
        """
        初始化海龟策略条件
        :param breakout_period: 突破周期
        :param stop_loss_period: 止损周期
        """
        self.breakout_period = breakout_period
        self.stop_loss_period = stop_loss_period
    
    def check_buy_condition(self, stock_code, data):
        """
        检查海龟买入条件
        :param stock_code: 股票代码
        :param data: 市场数据
        :return: 是否满足买入条件
        """
        if data is None:
            return False
        
        highs = data['high'].values
        closes = data['close'].values
        
        if len(highs) < self.breakout_period:
            return False
        
        # 突破20日高点
        breakout_high = np.max(highs[-self.breakout_period:])
        current_price = closes[-1]
        
        return current_price > breakout_high
    
    def check_sell_condition(self, stock_code, data, position):
        """
        检查海龟卖出条件
        :param stock_code: 股票代码
        :param data: 市场数据
        :param position: 持仓信息
        :return: 是否满足卖出条件
        """
        if data is None:
            return False
        
        lows = data['low'].values
        closes = data['close'].values
        
        if len(lows) < self.stop_loss_period:
            return False
        
        # 跌破10日低点
        breakout_low = np.min(lows[-self.stop_loss_period:])
        current_price = closes[-1]
        
        return current_price < breakout_low

class AStockConditions(StrategyConditions):
    """A股特殊条件类"""
    
    def __init__(self):
        """初始化A股特殊条件"""
        pass
    
    def check_buy_condition(self, stock_code, data):
        """
        检查A股买入条件
        :param stock_code: 股票代码
        :param data: 市场数据
        :return: 是否满足买入条件
        """
        # 这里可以添加A股特殊的买入条件
        # 例如：避免ST股票、避免连续跌停等
        return True
    
    def check_sell_condition(self, stock_code, data, position):
        """
        检查A股卖出条件
        :param stock_code: 股票代码
        :param data: 市场数据
        :param position: 持仓信息
        :return: 是否满足卖出条件
        """
        # 这里可以添加A股特殊的卖出条件
        # 例如：连续涨停后卖出等
        return False
