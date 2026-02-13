#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
远程交互模块
"""

import logging
import threading
import socket
import json

logger = logging.getLogger(__name__)

class RemoteController:
    """远程控制类"""
    
    def __init__(self, system):
        """
        初始化远程控制
        :param system: 系统实例
        """
        self.system = system
        self.server = None
        self.running = False
        self.thread = None
    
    def start(self):
        """启动远程控制服务"""
        logger.info("启动远程控制服务")
        self.running = True
        self.thread = threading.Thread(target=self._run_server)
        self.thread.daemon = True
        self.thread.start()
    
    def stop(self):
        """停止远程控制服务"""
        logger.info("停止远程控制服务")
        self.running = False
        if self.server:
            self.server.close()
        if self.thread:
            self.thread.join()
    
    def _run_server(self):
        """运行服务器"""
        try:
            self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server.bind(('0.0.0.0', self.system.config.remote_port))
            self.server.listen(5)
            logger.info(f"远程控制服务启动，端口: {self.system.config.remote_port}")
            
            while self.running:
                try:
                    client, addr = self.server.accept()
                    logger.info(f"接收到连接: {addr}")
                    self._handle_client(client)
                except socket.timeout:
                    continue
                except Exception as e:
                    logger.error(f"服务器错误: {e}")
        except Exception as e:
            logger.error(f"远程控制服务启动失败: {e}")
    
    def _handle_client(self, client):
        """
        处理客户端请求
        :param client: 客户端连接
        """
        try:
            data = client.recv(1024).decode('utf-8')
            if not data:
                return
            
            # 解析请求
            request = json.loads(data)
            response = self._process_request(request)
            
            # 发送响应
            client.send(json.dumps(response).encode('utf-8'))
        except Exception as e:
            logger.error(f"处理客户端请求失败: {e}")
        finally:
            client.close()
    
    def _process_request(self, request):
        """
        处理请求
        :param request: 请求数据
        :return: 响应数据
        """
        action = request.get('action', '')
        response = {'status': 'error', 'message': 'Unknown action'}
        
        if action == 'status':
            # 获取系统状态
            response = {
                'status': 'ok',
                'data': {
                    'running': self.system.running,
                    'positions': self.system.strategy.positions,
                    'stocks': self.system.config.stocks
                }
            }
        elif action == 'add_stock':
            # 添加股票
            stock_code = request.get('stock_code')
            if stock_code:
                if stock_code not in self.system.config.stocks:
                    self.system.config.stocks.append(stock_code)
                    response = {'status': 'ok', 'message': f'添加股票成功: {stock_code}'}
                else:
                    response = {'status': 'error', 'message': '股票已存在'}
            else:
                response = {'status': 'error', 'message': '缺少股票代码'}
        elif action == 'remove_stock':
            # 移除股票
            stock_code = request.get('stock_code')
            if stock_code:
                if stock_code in self.system.config.stocks:
                    self.system.config.stocks.remove(stock_code)
                    response = {'status': 'ok', 'message': f'移除股票成功: {stock_code}'}
                else:
                    response = {'status': 'error', 'message': '股票不存在'}
            else:
                response = {'status': 'error', 'message': '缺少股票代码'}
        elif action == 'stop':
            # 停止系统
            self.system.stop()
            response = {'status': 'ok', 'message': '系统已停止'}
        
        return response
