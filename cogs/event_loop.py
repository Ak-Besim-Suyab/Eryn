import random

from datetime import timedelta

import discord
from discord import SeparatorSpacing, ui
from discord.ext import commands, tasks

from config import NOTICE_CHANNEL
from cores import logger
from data import EVENTS
from data.schema.event import ENTITY, Event, EventEntity
from ui.view import NoticeView

TEXT_INTERACTION = "-# 對這則訊息回覆以進行互動 ([？](https://suyab42.notion.site/42d66f39eca680bf9741c73464ded6ed))"


class EventLoopCog(commands.Cog):
    """每 30 分鐘於通知頻道發送委託的迴圈任務"""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.loop.start()

    def cog_unload(self):
        self.loop.cancel()

    @tasks.loop(minutes=30)
    async def loop(self):
        # TODO: 從資料庫讀取事件池，目前固定使用 caravan
        pool = ["caravan"]

        # TODO: 從事件池中隨機選擇一個事件
        event_id = random.choice(pool)
        event    = EVENTS.get(event_id)
        if event is None:
            logger.warning(f"找不到事件：{event_id}")
            return

        channel = self.bot.get_channel(NOTICE_CHANNEL)
        if channel is None:
            logger.warning(f"找不到通知頻道：{NOTICE_CHANNEL}")
            return

        try:
            await channel.send(view=BountyView(event))
        except Exception as e:
            logger.exception(f"定時委託發送失敗：{e}")

    @loop.before_loop
    async def loop_wait(self):
        await self.bot.wait_until_ready()


class BountyView(ui.LayoutView):
    """委託初始視圖，僅顯示事件名稱與「接受委託」按鈕"""

    def __init__(self, event: Event):
        super().__init__(timeout=600)
        self.event = event
        self.expires_at  = discord.utils.utcnow() + timedelta(seconds=600)

        container = ui.Container()
        container.add_item(ui.TextDisplay(content=f"## 委託\n公會接收到新的委託：{event.text}"))
        container.add_item(ui.Separator())
        container.add_item(ui.TextDisplay(content=f"-# 委託將於 {discord.utils.format_dt(self.expires_at, 'R')} 失效"))

        accept_btn = ui.Button(label="接受", style=discord.ButtonStyle.secondary)
        accept_btn.callback = self.on_accept

        self.add_item(container)
        self.add_item(ui.ActionRow(accept_btn))

    async def on_accept(self, interaction: discord.Interaction):
        await interaction.response.send_message(view=EventView(self.event))


class EventView(ui.LayoutView):
    """接受委託後發送的事件視圖，顯示事件描述與可互動物件"""

    def __init__(self, event: Event):
        super().__init__(timeout=None)
        self.event = event

        container = ui.Container()
        container.add_item(ui.TextDisplay(content=f"## {event.text}\n>>> {event.description.strip()}"))
        container.add_item(ui.Separator(spacing=SeparatorSpacing.large))
        container.add_item(ui.TextDisplay(content="## 可互動物件"))

        entities: tuple[EventEntity, ...] = self.event.get(ENTITY) or ()
        if entities:
            for entity in entities:
                quantity = random.randint(1, 3)
                text     = (
                    f"**{entity.name}**（{quantity}）\n-# - *{entity.description}*"
                    if entity.description
                    else f"**{entity.name}**（{quantity}）"
                )
                container.add_item(
                    ui.Section(
                        text,
                        accessory=EntitySelectButton(entity, quantity),
                    )
                )
        else:
            container.add_item(ui.TextDisplay(content="> *目前沒有可互動的物件。*"))

        self.add_item(container)


class EntitySelectButton(ui.Button):
    """選擇可互動物件的按鈕"""

    def __init__(self, entity: EventEntity, quantity: int):
        super().__init__(label="選擇", style=discord.ButtonStyle.secondary)
        self.entity   = entity
        self.quantity = quantity

    async def callback(self, interaction: discord.Interaction):
        # TODO: 後續建構物件互動邏輯
        await interaction.response.send_message(
            view=NoticeView(f"已選擇「**{self.entity.name}**」"),
            ephemeral=True,
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(EventLoopCog(bot))
