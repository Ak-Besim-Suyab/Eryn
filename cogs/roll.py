import random

from dataclasses import dataclass

import discord
from discord import app_commands, ui
from discord.ext import commands

from data import EVENTS, ITEMS, REGIONS
from data.enums import AttributeName
from data.schema import Choice, Event, Region
from data.schema.event import CHOICE
from lib import action
from lib.util import dice, RollResult
from ui.button import RollResultButton


def _build_notice_view(message: str, title: str | None = None) -> ui.LayoutView:
    """建立僅包含文字提示的容器視圖"""
    container = ui.Container()

    if title:
        container.add_item(ui.TextDisplay(content=f"## {title}"))

    container.add_item(ui.TextDisplay(content=message))

    view = ui.LayoutView()
    view.add_item(container)
    return view

@dataclass
class Session:
    pass

class RollCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="擲骰", description="投擲骰子並開始冒險")
    async def roll(self, interaction: discord.Interaction):

        # 擲骰子
        roll = dice.roll(20, 5)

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
            await interaction.response.send_message(
                view=_build_notice_view(
                    "你在附近四處探索了一番，但暫時沒有發現特別的事件。",
                    title=region.name,
                ),
                ephemeral=True,
            )
            return

        await interaction.response.send_message(view=RollEventView(interaction, roll, region, event))


class RollEventView(ui.LayoutView):
    def __init__(self, interaction: discord.Interaction, roll: RollResult, region: Region, event: Event):
        super().__init__(timeout=None)

        self.interaction = interaction
        self.roll        = roll
        self.region      = region
        self.event       = event

        self.render()

    def render(self):
        container = ui.Container()

        if self.event.image:
            container.add_item(ui.MediaGallery().add_item(media=self.event.image))
            # container.add_item(ui.Separator(spacing=discord.SeparatorSpacing.large))

        container.add_item(ui.TextDisplay(content=f"### {self.interaction.user.display_name}"))
        container.add_item(ui.Section(self.event.text, accessory=RollResultButton(self.roll)))
        container.add_item(ui.TextDisplay(content=f"**要做什麼？**"))

        choices = self.event.get(CHOICE) or ()
        if choices:
            for choice in choices:
                container.add_item(ui.Separator())
                container.add_item(
                    ui.Section(
                        self.get_choice_content(choice),
                        accessory=ChoiceButton(self.interaction.user.id, self.region, self.event.id, choice),
                    )
                )

        self.clear_items()
        self.add_item(container)

    def get_choice_content(self, choice: Choice) -> str:
        if choice.requirement:
            for key, value in choice.requirement.items():
                if key == "item":
                    item = ITEMS.get(value)
                    if item:
                        return f"**{choice.label}**\n-# 需要物品：{item.name}"
                elif key == "attribute":
                    for attr, min_value in value.items():
                        attr_name = AttributeName(attr)
                        return f"**{choice.label}**\n-# {attr_name.label}難度：{min_value}"

        return f"**{choice.label}**"


class ChoiceButton(ui.Button):
    def __init__(self, owner_id: int, region: Region, event_id: str, choice: Choice):
        self.owner_id = owner_id
        self.region   = region
        self.event_id = event_id
        self.choice   = choice

        super().__init__(label="選擇", style=discord.ButtonStyle.secondary)

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(
                view=_build_notice_view(f"這個事件屬於 <@{self.owner_id}>。"),
                ephemeral=True,
            )
            return

        ctx = action.ActionContext(interaction=interaction, choice=self.choice, region=self.region)
        result = action.resolve(ctx)
        view = result.view or _build_notice_view(result.text)
        await interaction.response.send_message(view=view)


async def setup(bot: commands.Bot):
    await bot.add_cog(RollCog(bot))
