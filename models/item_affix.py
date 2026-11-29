from peewee import *
from cores.database import BaseModel
from models.item_stack import ItemStack

class ItemAffix(BaseModel):
    item = ForeignKeyField(ItemStack, backref='affixes', on_delete='CASCADE')
    scope = TextField()
    stat = TextField()
    operator = TextField()
    value = IntegerField()