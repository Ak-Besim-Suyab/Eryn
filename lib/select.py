from discord import ui

from lib import builder

from cores import event_bus
from cores import logger

from data import CONTAINERS
from data.schema.event import SelectEvent

async def post_guide(event: SelectEvent):
    view = ui.LayoutView(timeout = None).add_item(builder.build_container(CONTAINERS.get("post_guide")))
    await event.interaction.response.send_message(view = view, ephemeral = True)

def register():
    # 註冊小酒館指南選單
    event_bus.subscribe(SelectEvent, "tavern_guide", post_guide)
    
    logger.info("✅ Select Event Successfully Registered.")