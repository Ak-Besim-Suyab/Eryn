import datetime
import random

import discord
from discord import ui
from discord.ext import commands, tasks

from config import NOTICE_CHANNEL, timezone
from cores import logger
from data import EVENTS, LOOT_TABLES
from data.enums import MaterialName
from data.schema.event import ENTITY, Event, EventEntity
from data.schema.item import LOOT, Loot
from lib import item
from lib.system import reward
from lib.util import dice
from ui.button import INVENTORY_BUTTON, RollResultButton
from ui.view import NoticeView

TEXT_INTERACTION = "-# 對這則訊息回覆以進行互動 ([？](https://suyab42.notion.site/42d66f39eca680bf9741c73464ded6ed))"

# 每個整點觸發
HOURLY = [datetime.time(hour=h, minute=0, tzinfo=timezone) for h in range(24)]


class EventLoopCog(commands.Cog):
    """每個整點於通知頻道發送事件的迴圈任務"""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.loop.start()

    def cog_unload(self):
        self.loop.cancel()

    @tasks.loop(time=HOURLY)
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
            await channel.send(view=EventView(event))
        except Exception as e:
            logger.exception(f"定時事件發送失敗：{e}")

    @loop.before_loop
    async def loop_wait(self):
        await self.bot.wait_until_ready()


class EventView(ui.LayoutView):
    """顯示事件描述與可互動物件選單的視圖"""

    def __init__(self, event: Event):
        super().__init__(timeout=None)
        self.event = event
        self.render()

    def render(self):
        container = ui.Container()

        if self.event.image:
            container.add_item(ui.MediaGallery().add_item(media=self.event.image))
            container.add_item(ui.Separator())

        container.add_item(ui.TextDisplay(content=f"## {self.event.text}\n>>> {self.event.lore.strip()}"))

        entities: tuple[EventEntity, ...] = self.event.get(ENTITY) or ()
        if entities:
            container.add_item(ui.Separator())
            container.add_item(ui.ActionRow(EntitySelect(entities)))

        self.clear_items()
        self.add_item(container)


class EntitySelect(ui.Select):
    """選擇可互動物件的下拉選單"""

    def __init__(self, entities: tuple[EventEntity, ...]):
        self.entities = entities

        options = [
            discord.SelectOption(
                label       = entity.name,
                description = entity.description[:100] if entity.description else None,
                value       = str(idx),
            )
            for idx, entity in enumerate(entities)
        ]

        super().__init__(
            placeholder = "選擇可互動物件",
            options     = options,
        )

    async def callback(self, interaction: discord.Interaction):
        entity = self.entities[int(self.values[0])]

        if isinstance(self.view, EventView):
            self.view.render()
            await interaction.response.edit_message(view=self.view)
            await interaction.followup.send(view=EntityView(entity), ephemeral=True)
            return

        await interaction.response.send_message(view=EntityView(entity), ephemeral=True)


class EntityView(ui.LayoutView):
    """顯示單一互動物件資訊與可用動作選單的視圖"""

    def __init__(self, entity: EventEntity):
        super().__init__(timeout=None)
        self.entity = entity
        self.render()

    def render(self):
        container = ui.Container()
        container.add_item(ui.TextDisplay(content=f"### {self.entity.name}"))

        if self.entity.description:
            container.add_item(ui.TextDisplay(content=f"> {self.entity.description}"))

        container.add_item(ui.ActionRow(EntityActionSelect(self.entity)))

        self.clear_items()
        self.add_item(container)


class EntityActionSelect(ui.Select):
    """依據互動物件的 components 列出可執行動作的選單"""

    def __init__(self, entity: EventEntity):
        self.entity = entity

        placeholder = "要做什麼？"
        disabled    = False

        actions = []
        if entity.has(LOOT):
            actions.append(("拾取", "loot"))

        options = [
            discord.SelectOption(label=label, value=value)
            for label, value in actions
        ]

        if not options:
            placeholder = "沒有可用行動"
            disabled    = True
            options.append(discord.SelectOption(label="無", value="null"))

        super().__init__(
            placeholder = placeholder,
            options     = options,
            disabled    = disabled,
        )

    async def callback(self, interaction: discord.Interaction):
        if isinstance(self.view, EntityView):
            self.view.render()
            await interaction.response.edit_message(view=self.view)
            send = interaction.followup.send
        else:
            send = interaction.response.send_message

        match self.values[0]:
            case "loot":
                await send(view=LootResultView(interaction, self.entity))
            case _:
                await send(
                    view=NoticeView(f"無法對{self.entity.name}執行該動作。"),
                    ephemeral=True,
                )


class LootResultView(ui.LayoutView):
    """拾取互動物件戰利品的結果視圖"""

    def __init__(self, interaction: discord.Interaction, entity: EventEntity):
        super().__init__(timeout=None)
        self.interaction = interaction
        self.entity      = entity

        loot: Loot | None = entity.get(LOOT)
        difficulty        = loot.difficulty if loot else 0
        display_name      = interaction.user.display_name

        self.result = dice.roll(20, difficulty, base=min(2, difficulty))

        if self.result.is_success():
            template   = loot.message.success if loot and loot.message.success else f"{{display_name}}在{entity.name}中翻找，獲得了一些物品。"
            self.items = roll_loot(interaction, entity)
        else:
            template   = loot.message.failure if loot and loot.message.failure else f"{{display_name}}在{entity.name}中翻找，但什麼都沒有找到。"
            self.items = []

        self.message = template.format(display_name=display_name)

        self.render()

    def render(self):
        container = ui.Container()
        container.add_item(ui.TextDisplay(content=f"### {self.interaction.user.display_name}"))
        container.add_item(
            ui.Section(
                self.message,
                accessory=RollResultButton(self.result),
            )
        )

        if self.result.is_success() and self.items:
            container.add_item(ui.Separator())
            container.add_item(ui.TextDisplay(content="-# 獲得物品\n" + "\n".join(self.items)))

        self.clear_items()
        self.add_item(container)
        self.add_item(ui.ActionRow(INVENTORY_BUTTON))


def roll_loot(interaction: discord.Interaction, entity: EventEntity) -> list[str]:
    """依互動物件的 loot 元件抽取戰利品並發放獎勵"""
    loot: Loot | None = entity.get(LOOT)
    if loot is None or not loot.loot_tables:
        return []

    items = []
    for table_id in loot.loot_tables:
        loot_table = LOOT_TABLES.get(table_id)
        if loot_table is None:
            logger.warning(f"找不到戰利品表：{table_id}")
            continue

        loots = loot_table.roll()
        for (item_type, item_id), quantity in loots.items():
            reward.give(interaction.user.id, item_type, item_id, quantity)

            if item_type in ("material", "resource") and item_id in MaterialName:
                mat = MaterialName(item_id)
                items.append(f"{mat.icon} {mat.label} ‧ {quantity}")
            else:
                items.append(item.fmtstr_short(item_id, quantity))

    return items


async def setup(bot: commands.Bot):
    await bot.add_cog(EventLoopCog(bot))
