#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据持久化模块
"""

import logging
import json
import os

logger = logging.getLogger(__name__)

class Persistence:
    """数据持久化类"""
    
    def __init__(self):
        """初始化持久化模块"""
        logger.info("初始化数据持久化模块")
    
    def save(self, state):
        """
        保存系统状态
        :param state: 系统状态
        """
        try:
            from config import Config
            config = Config()
            
            # 保存状态到文件
            with open(config.state_file, 'w', encoding='utf-8') as f:
                json.dump(state, f, ensure_ascii=False, indent=2)
            
            logger.info(f"系统状态已保存到: {config.state_file}")
        except Exception as e:
            logger.error(f"保存系统状态失败: {e}")
    
    def load(self):
        """
        加载系统状态
        :return: 系统状态
        """
        try:
            from config import Config
            config = Config()
            
            # 检查文件是否存在
            if not os.path.exists(config.state_file):
                logger.info(f"状态文件不存在: {config.state_file}")
                return {}
            
            # 加载状态
            with open(config.state_file, 'r', encoding='utf-8') as f:
                state = json.load(f)
            
            logger.info(f"成功从{config.state_file}加载系统状态")
            return state
        except Exception as e:
            logger.error(f"加载系统状态失败: {e}")
            return {}
