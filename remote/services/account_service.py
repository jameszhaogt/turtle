from typing import Dict, Any, List, Optional
from remote.qmt.xtquant_wrapper import XtQuantWrapper
from shared.database import Database


class AccountService:
    def __init__(self, qmt: XtQuantWrapper, db: Database):
        self.qmt = qmt
        self.db = db
    
    def get_account(self) -> Optional[Dict[str, Any]]:
        return self.qmt.query_account()
    
    def get_positions(self) -> List[Dict[str, Any]]:
        return self.qmt.query_positions()
    
    async def save_account_snapshot(self):
        account = self.get_account()
        if account:
            await self.db.save_account_snapshot(account)
    
    async def sync_positions(self):
        positions = self.get_positions()
        for pos in positions:
            await self.db.save_position(pos)
