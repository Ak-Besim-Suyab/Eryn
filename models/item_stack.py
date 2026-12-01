"""該模組為道具堆疊模型，統一紀錄玩家持有的堆疊道具與裝備槽位狀態。
"""
from peewee import *
from cores.database import BaseModel
from .player import Player


class ItemStack(BaseModel):
    player   = ForeignKeyField(Player, backref='item_stacks', on_delete='CASCADE')
    
    item_id  = TextField()
    quantity = IntegerField(default=1)
    slot     = TextField(null=True)

    class Meta:
        indexes = (
            (('player', 'item_id'), False),
            (('player', 'slot'), True),
        )

    @property
    def item(self):
        from data import ITEMS
        return ITEMS.get(self.item_id)