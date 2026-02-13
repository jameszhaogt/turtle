from enum import Enum


class AlertLevel(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class TradeAction(str, Enum):
    OPEN = "open"
    ADD = "add"
    CLOSE = "close"
    STOP = "stop"


DEFAULT_STRATEGY_PARAMS = {
    "entry_period": 20,
    "exit_period": 10,
    "stop_multiplier": 2.0,
    "risk_ratio": 0.01,
    "max_units": 4,
    "add_unit_threshold": 0.5,
}

DEFAULT_RISK_PARAMS = {
    "max_single_position": 0.2,
    "max_total_position": 0.8,
    "max_daily_loss": 0.03,
    "max_order_fail_count": 3,
}

API_TIMEOUT = 10
HEARTBEAT_INTERVAL = 30
HEARTBEAT_TIMEOUT = 60
