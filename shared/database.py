import aiosqlite
import json
from datetime import datetime
from typing import List, Optional
from contextlib import asynccontextmanager


class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._conn = None
    
    @asynccontextmanager
    async def get_connection(self):
        conn = await aiosqlite.connect(self.db_path)
        conn.row_factory = aiosqlite.Row
        try:
            yield conn
        finally:
            await conn.close()
    
    async def init_tables(self):
        async with self.get_connection() as conn:
            await conn.executescript('''
                CREATE TABLE IF NOT EXISTS symbols (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT NOT NULL UNIQUE,
                    name TEXT,
                    type TEXT DEFAULT 'stock',
                    allocate_ratio REAL DEFAULT 0.1,
                    max_position REAL DEFAULT 0.2,
                    enabled INTEGER DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                
                CREATE TABLE IF NOT EXISTS positions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    direction TEXT,
                    volume INTEGER,
                    avg_cost REAL,
                    current_price REAL,
                    units INTEGER,
                    entry_price REAL,
                    stop_price REAL,
                    n_value REAL,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id TEXT UNIQUE,
                    symbol TEXT,
                    direction TEXT,
                    price REAL,
                    volume INTEGER,
                    filled_volume INTEGER,
                    status TEXT,
                    order_type TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                
                CREATE TABLE IF NOT EXISTS trade_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT,
                    action TEXT,
                    price REAL,
                    volume INTEGER,
                    profit REAL,
                    reason TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                
                CREATE TABLE IF NOT EXISTS system_state (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT UNIQUE,
                    value TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                
                CREATE TABLE IF NOT EXISTS account_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    total_asset REAL,
                    available REAL,
                    market_value REAL,
                    profit_today REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            ''')
            await conn.commit()
    
    async def save_position(self, position: dict):
        async with self.get_connection() as conn:
            await conn.execute('''
                INSERT OR REPLACE INTO positions 
                (symbol, direction, volume, avg_cost, current_price, units, entry_price, stop_price, n_value, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                position['symbol'], position['direction'], position['volume'],
                position['avg_cost'], position['current_price'], position['units'],
                position['entry_price'], position['stop_price'], position['n_value'],
                datetime.now()
            ))
            await conn.commit()
    
    async def load_positions(self) -> List[dict]:
        async with self.get_connection() as conn:
            cursor = await conn.execute('SELECT * FROM positions')
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
    
    async def delete_position(self, symbol: str):
        async with self.get_connection() as conn:
            await conn.execute('DELETE FROM positions WHERE symbol = ?', (symbol,))
            await conn.commit()
    
    async def save_order(self, order: dict):
        async with self.get_connection() as conn:
            await conn.execute('''
                INSERT OR REPLACE INTO orders 
                (order_id, symbol, direction, price, volume, filled_volume, status, order_type, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                order['order_id'], order['symbol'], order['direction'],
                order['price'], order['volume'], order['filled_volume'],
                order['status'], order['order_type'],
                order.get('created_at', datetime.now()), datetime.now()
            ))
            await conn.commit()
    
    async def load_orders(self, status: Optional[str] = None) -> List[dict]:
        async with self.get_connection() as conn:
            if status:
                cursor = await conn.execute('SELECT * FROM orders WHERE status = ?', (status,))
            else:
                cursor = await conn.execute('SELECT * FROM orders')
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
    
    async def save_trade_log(self, log: dict):
        async with self.get_connection() as conn:
            await conn.execute('''
                INSERT INTO trade_logs (symbol, action, price, volume, profit, reason, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                log['symbol'], log['action'], log['price'],
                log['volume'], log['profit'], log['reason'], datetime.now()
            ))
            await conn.commit()
    
    async def save_state(self, key: str, value: str):
        async with self.get_connection() as conn:
            await conn.execute('''
                INSERT OR REPLACE INTO system_state (key, value, updated_at)
                VALUES (?, ?, ?)
            ''', (key, value, datetime.now()))
            await conn.commit()
    
    async def load_state(self, key: str) -> Optional[str]:
        async with self.get_connection() as conn:
            cursor = await conn.execute('SELECT value FROM system_state WHERE key = ?', (key,))
            row = await cursor.fetchone()
            return row['value'] if row else None
    
    async def save_account_snapshot(self, snapshot: dict):
        async with self.get_connection() as conn:
            await conn.execute('''
                INSERT INTO account_snapshots (total_asset, available, market_value, profit_today, created_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                snapshot['total_asset'], snapshot['available'],
                snapshot['market_value'], snapshot['profit_today'], datetime.now()
            ))
            await conn.commit()
    
    async def load_symbols(self) -> List[dict]:
        async with self.get_connection() as conn:
            cursor = await conn.execute('SELECT * FROM symbols WHERE enabled = 1')
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
    
    async def save_symbol(self, symbol: dict):
        async with self.get_connection() as conn:
            await conn.execute('''
                INSERT OR REPLACE INTO symbols (code, name, type, allocate_ratio, max_position, enabled, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                symbol['code'], symbol['name'], symbol.get('type', 'stock'),
                symbol.get('allocate_ratio', 0.1), symbol.get('max_position', 0.2),
                symbol.get('enabled', 1), datetime.now()
            ))
            await conn.commit()
