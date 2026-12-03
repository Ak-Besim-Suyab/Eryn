import asyncio
import random

from datetime import timedelta
from typing import Callable

import discord
from discord import app_commands, ui
from discord.ext import commands

from data import EVENTS, REGIONS, ITEMS
from data.schema import (
    Choice,
    Event,
    Region,
    EventEntity,
    CHOICE,
    ENTITY,
)

from lib import action, condition
from lib.util import dice, RollResult

from ui.button import RollResultButton
from ui.view import CollectResultView, NoticeView


class RollCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.active_views: dict[int, RollEventView] = {}

    @app_commands.command(name="擲骰", description="投擲骰子並開始冒險")
    async def roll(self, interaction: discord.Interaction):

        # 擲骰子
        roll = dice.roll(20, 2)

        # 根據結果決定地區池
        if roll.is_success():
            pools = ["boreal_forest"]
        else:
            pools = ["void"]

        region = REGIONS.get(random.choice(pools))

        # 檢查地區是否存在
        if region is None:
            raise ValueError("找不到地區資料")

        # 從事件池中隨機選擇一個事件
        event = None
        if region.events:
            weights = [entry.weight for entry in region.events]
            chosen = random.choices(region.events, weights=weights, k=1)[0]
            event = EVENTS.get(chosen.id)
        
        if event is None:
            await interaction.response.send_message(view=NoticeView("你沒有發現特別的事件."), ephemeral=True)
            return

        # 建立事件視圖
        view = RollEventView(
            interaction,
            roll,
            region,
            event,
            on_expire=lambda message_id: self.active_views.pop(message_id, None),
        )

        # 發送回應
        response = await interaction.response.send_message(view=view)

        # 將本次回應的來源存入 view 中，以便後續使用
        view.message = response.resource
        if view.message is not None:
            self.active_views[view.message.id] = view

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):

        # 檢查是否為機器人訊息或是否為回覆訊息
        if message.author.bot or not message.reference:
            return

        # 檢查回覆訊息的類型
        if message.reference.type != discord.MessageReferenceType.default:
            return

        # 查詢回覆訊息是否有對應的視圖
        view = self.active_views.get(message.reference.message_id)
        if view is None:
            return

        await view.on_reply(message)


class RollEventView(ui.LayoutView):
    def __init__(
        self,
        interaction : discord.Interaction,
        roll        : RollResult,
        region      : Region,
        event       : Event,
        timeout     : float = 300.0,
        on_expire   : Callable[[int], None] | None = None,
    ):
        super().__init__(timeout=timeout)

        self.interaction = interaction
        self.roll        = roll
        self.region      = region
        self.event       = event
        self.expires_at  = discord.utils.utcnow() + timedelta(seconds=timeout)
        
        self.joined: list[int] = []

        self.message    : discord.Message | None = None
        self._on_expire = on_expire
        self._lock      = asyncio.Lock()

        # NOTE: 後續修改為事件開始時，隨機抽取物品，後續可以透過調查或感知檢定增加
        self.entities: tuple[EventEntity, ...] = self.event.get(ENTITY) if self.event.has(ENTITY) else ()

        self.render()

    def render(self):
        container = ui.Container()

        container.add_item(ui.TextDisplay(content=f"## {self.region.name}"))

        if self.event.image:
            container.add_item(ui.MediaGallery().add_item(media=self.event.image))
            container.add_item(ui.Separator())

        container.add_item(ui.Section(f"**{self.event.text}**", accessory=RollResultButton(self.roll)))
        container.add_item(ui.Separator())

        entity_descriptions = []
        if self.entities:
            for entity in self.entities:
                entity_descriptions.append(f"- {entity.description}")
        else:
            entity_descriptions.append("> *無*")
        
        container.add_item(ui.TextDisplay(content="**已發現的結果**"))
        container.add_item(ui.TextDisplay(content="\n".join(entity_descriptions)))
        container.add_item(ui.Separator())

        container.add_item(ui.TextDisplay(content=f"-# 節點將於 {discord.utils.format_dt(self.expires_at, 'R')} 消失"))

        self.clear_items()
        self.add_item(container)

        # choices = self.event.get(CHOICE) or ()
        # if choices:
        #     self.add_item(
        #         ui.ActionRow(
        #             ChoiceSelect(self.interaction, self.region, self.event, choices)
        #         )
        #     )

    async def on_reply(self, message: discord.Message):
        """有使用者回覆節點訊息時提升節點等級，並檢查是否包含關鍵字"""
        async with self._lock:
            if message.author.id not in self.joined:
                self.joined.append(message.author.id)

                if self.message is not None:
                    self.render()
                    try:
                        await self.message.edit(view=self)
                    except discord.HTTPException:
                        pass  # 訊息可能已被刪除
            
            if "調查" in message.content:
                await message.reply("你仔細觀察四周", mention_author=False)

            # 判斷回覆訊息是否包含關鍵字
            if "收集" in message.content:
                result = dice.roll(20, 5)
                await message.reply(view=CollectResultView(message.author, result), mention_author=False)

    async def on_timeout(self):
        if self.message is None:
            return

        if self._on_expire is not None:
            self._on_expire(self.message.id)

        try:
            await self.message.edit(view=NoticeView("節點已消失，這裡再也沒有任何東西。"))
        except discord.HTTPException:
            pass  # 訊息可能已被刪除

class ChoiceSelect(ui.Select):
    def __init__(
        self,
        interaction : discord.Interaction,
        region      : Region,
        event       : Event,
        choices     : tuple[Choice, ...],
    ):
        self.interaction = interaction
        self.region      = region
        self.event       = event
        self.choices     = choices

        options = [
            discord.SelectOption(
                label       = choice.label,
                emoji       = choice.emoji,
                description = self.description(choice),
                value       = str(idx),
            )
            for idx, choice in enumerate(choices)
        ]

        super().__init__(
            placeholder="要做什麼？",
            options=options,
        )

    @staticmethod
    def description(choice: Choice) -> str | None:
        """組合選項的描述與條件摘要"""
        parts = []

        if choice.description:
            parts.append(choice.description)

        for req in choice.requirements:
            parts.append(req.describe())

        return "｜".join(parts)[:100] if parts else None

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.interaction.user.id:
            await interaction.response.send_message(
                view=NoticeView(f"這個事件屬於 <@{self.interaction.user.id}>。"),
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True)

        choice = self.choices[int(self.values[0])]

        # 檢查條件
        success, msg = condition.check_all(choice.requirements, interaction.user.id)

        if success:
            ctx       = action.ActionContext(interaction=interaction, choice=choice, region=self.region)
            result    = action.resolve(ctx)
            next_view = result.view or NoticeView(result.text)
        else:
            next_view = NoticeView(msg, title=interaction.user.display_name)

        if isinstance(self.view, RollEventView):
            v = self.view
            v.render()
            await interaction.edit_original_response(view=v)

        await interaction.followup.send(view=next_view, ephemeral=not success)


async def setup(bot: commands.Bot):
    await bot.add_cog(RollCog(bot))
