from typing import Optional
import requests
import logging

logger = logging.getLogger(__name__)


class AlertService:
    def __init__(self, webhook_url: str = ""):
        self.webhook_url = webhook_url
    
    def send_alert(
        self,
        level: str,
        title: str,
        message: str
    ) -> bool:
        if not self.webhook_url:
            logger.warning("未配置webhook_url，跳过报警")
            return False
        
        try:
            content = f"**[{level}]** {title}\n\n{message}\n\n时间: {self._get_now()}"
            
            if "qyapi.weixin.qq.com" in self.webhook_url:
                return self._send_wechat(content)
            elif "oapi.dingtalk.com" in self.webhook_url:
                return self._send_dingtalk(content)
            else:
                return self._send_generic(content)
        except Exception as e:
            logger.error(f"发送报警失败: {e}")
            return False
    
    def _send_wechat(self, content: str) -> bool:
        payload = {
            "msgtype": "markdown",
            "markdown": {"content": content}
        }
        response = requests.post(self.webhook_url, json=payload, timeout=5)
        return response.status_code == 200
    
    def _send_dingtalk(self, content: str) -> bool:
        payload = {
            "msgtype": "markdown",
            "markdown": {"title": "交易报警", "text": content}
        }
        response = requests.post(self.webhook_url, json=payload, timeout=5)
        return response.status_code == 200
    
    def _send_generic(self, content: str) -> bool:
        payload = {"content": content}
        response = requests.post(self.webhook_url, json=payload, timeout=5)
        return response.status_code == 200
    
    def _get_now(self) -> str:
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def alert_critical(self, title: str, message: str):
        self.send_alert("CRITICAL", title, message)
    
    def alert_warning(self, title: str, message: str):
        self.send_alert("WARNING", title, message)
    
    def alert_info(self, title: str, message: str):
        self.send_alert("INFO", title, message)
