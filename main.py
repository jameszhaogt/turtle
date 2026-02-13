#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
量化交易主程序
"""

import time
import logging
from config import Config
from trader import Trader
from market import Market
from turtle_strategy import TurtleStrategy
from remote import RemoteController
from persistence import Persistence

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SuperpowersQuant:
    """超级量化交易系统"""
    
    def __init__(self):
        """初始化系统"""
        self.config = Config()
        self.persistence = Persistence()
        self.market = Market()
        self.trader = Trader()
        self.strategy = TurtleStrategy(self.market, self.trader, self.config)
        self.remote = RemoteController(self)
        self.running = False
    
    def start(self):
        """启动系统"""
        logger.info("启动超级量化交易系统")
        self.running = True
        
        # 加载之前的状态
        self.load_state()
        
        # 启动远程控制
        self.remote.start()
        
        try:
            while self.running:
                # 执行策略
                self.strategy.execute()
                # 保存状态
                self.save_state()
                # 休眠
                time.sleep(self.config.check_interval)
        except KeyboardInterrupt:
            logger.info("用户中断系统")
        finally:
            self.stop()
    
    def stop(self):
        """停止系统"""
        logger.info("停止超级量化交易系统")
        self.running = False
        self.remote.stop()
        self.save_state()
    
    def load_state(self):
        """加载系统状态"""
        state = self.persistence.load()
        if state:
            logger.info("成功加载系统状态")
            # 恢复策略状态
            if 'strategy' in state:
                self.strategy.load_state(state['strategy'])
    
    def save_state(self):
        """保存系统状态"""
        state = {
            'strategy': self.strategy.get_state()
        }
        self.persistence.save(state)
        logger.info("系统状态已保存")

if __name__ == "__main__":
    system = SuperpowersQuant()
    system.start()
