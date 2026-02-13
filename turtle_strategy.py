#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
海龟交易策略模块
"""

import logging
from strategy_conditions import TurtleConditions, AStockConditions

logger = logging.getLogger(__name__)

class TurtleStrategy:
    """海龟交易策略类"""
    
    def __init__(self, market, trader, config):
        """
        初始化海龟策略
        :param market: 市场数据模块
        :param trader: 交易执行模块
        :param config: 配置模块
        """
        self.market = market
        self.trader = trader
        self.config = config
        self.positions = {}
        self.state = {}
        # 初始化策略条件
        self.turtle_conditions = TurtleConditions(
            breakout_period=config.breakout_period,
            stop_loss_period=config.stop_loss_period
        )
        self.astock_conditions = AStockConditions()
    
    def execute(self):
        """执行交易策略"""
        logger.info("执行海龟交易策略")
        
        for stock_code in self.config.stocks:
            # 获取K线数据
            kline_data = self.market.get_kline(stock_code, count=self.config.breakout_period + 10)
            if kline_data is None:
                continue
            
            # 计算交易信号
            signal = self.calculate_signal(stock_code, kline_data)
            
            # 执行交易
            if signal == 'buy':
                self.enter_position(stock_code)
            elif signal == 'sell':
                self.exit_position(stock_code)
    
    def calculate_signal(self, stock_code, kline_data):
        """
        计算交易信号
        :param stock_code: 股票代码
        :param kline_data: K线数据
        :return: 交易信号
        """
        # 检查是否有持仓
        has_position = stock_code in self.positions
        
        # 买入信号
        if not has_position:
            # 检查海龟买入条件
            if self.turtle_conditions.check_buy_condition(stock_code, kline_data):
                # 检查A股特殊买入条件
                if self.astock_conditions.check_buy_condition(stock_code, kline_data):
                    logger.info(f"{stock_code} 买入信号")
                    return 'buy'
        
        # 卖出信号
        if has_position:
            # 检查海龟卖出条件
            if self.turtle_conditions.check_sell_condition(stock_code, kline_data, self.positions[stock_code]):
                logger.info(f"{stock_code} 卖出信号")
                return 'sell'
            # 检查A股特殊卖出条件
            if self.astock_conditions.check_sell_condition(stock_code, kline_data, self.positions[stock_code]):
                logger.info(f"{stock_code} A股特殊卖出信号")
                return 'sell'
        
        return 'hold'
    
    def enter_position(self, stock_code):
        """
        建立持仓
        :param stock_code: 股票代码
        """
        try:
            # 获取当前价格
            current_price = self.market.get_current_price(stock_code)
            if current_price is None:
                return
            
            # 计算买入数量
            available_cash = self.trader.get_available_cash()
            buy_cash = available_cash * self.config.unit_size
            volume = int(buy_cash / current_price / 100) * 100  # 按100股整数倍
            
            if volume > 0:
                # 执行买入
                result = self.trader.buy(stock_code, current_price, volume)
                if result:
                    self.positions[stock_code] = {
                        'price': current_price,
                        'volume': volume,
                        'time': self.get_current_time()
                    }
                    logger.info(f"成功建立{stock_code}的持仓")
        except Exception as e:
            logger.error(f"建立持仓失败: {e}")
    
    def exit_position(self, stock_code):
        """
        退出持仓
        :param stock_code: 股票代码
        """
        try:
            if stock_code in self.positions:
                position = self.positions[stock_code]
                current_price = self.market.get_current_price(stock_code)
                if current_price is None:
                    return
                
                # 执行卖出
                result = self.trader.sell(stock_code, current_price, position['volume'])
                if result:
                    # 计算盈亏
                    profit = (current_price - position['price']) * position['volume']
                    logger.info(f"成功退出{stock_code}的持仓，盈亏: {profit}")
                    del self.positions[stock_code]
        except Exception as e:
            logger.error(f"退出持仓失败: {e}")
    
    def get_current_time(self):
        """
        获取当前时间
        :return: 当前时间
        """
        import time
        return time.strftime('%Y-%m-%d %H:%M:%S')
    
    def get_state(self):
        """
        获取策略状态
        :return: 策略状态
        """
        return {
            'positions': self.positions,
            'state': self.state
        }
    
    def load_state(self, state):
        """
        加载策略状态
        :param state: 策略状态
        """
        if 'positions' in state:
            self.positions = state['positions']
        if 'state' in state:
            self.state = state['state']
        logger.info(f"加载策略状态成功，当前持仓: {len(self.positions)}")
