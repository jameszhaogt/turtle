#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统配置
"""

class Config:
    """系统配置类"""
    
    def __init__(self):
        """初始化配置"""
        # 交易配置
        self.stocks = ['000001.SZ', '510050.SH']  # 股票和ETF列表
        self.total_capital = 1000000  # 总资金池
        self.check_interval = 60  # 检查间隔（秒）
        
        # 海龟策略配置
        self.breakout_period = 20  # 突破周期
        self.stop_loss_period = 10  # 止损周期
        self.unit_size = 0.1  # 每单位资金比例
        
        # 远程控制配置
        self.remote_port = 8888  # 远程控制端口
        
        # 持久化配置
        self.state_file = 'state.json'  # 状态文件
