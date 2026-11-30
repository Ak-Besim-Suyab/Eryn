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
            container.add_item(ui.Separator(spacing=discord.SeparatorSpacing.large))

        container.add_item(ui.TextDisplay(content=f"### {self.interaction.user.display_name}"))
        container.add_item(ui.Section(self.event.text, accessory=RollResultButton(self.roll)))

        self.clear_items()
        self.add_item(container)

        choices = self.event.get(CHOICE) or ()
        if choices:
            self.add_item(
                ui.ActionRow(
                    ChoiceSelect(self.interaction, self.region, self.event, choices)
                )
            )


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

        if choice.requirement:
            for key, value in choice.requirement.items():
                if key == "item":
                    item = ITEMS.get(value)
                    if item:
                        parts.append(f"需要物品：{item.name}")
                elif key == "attribute":
                    if isinstance(value, dict):
                        for attr, min_value in value.items():
                            attr_name = AttributeName(attr)
                            parts.append(f"{attr_name.label}難度：{min_value}")
                    else:
                        attr_name = AttributeName(value)
                        parts.append(f"{attr_name.label}檢定")

        return "｜".join(parts)[:100] if parts else None

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.interaction.user.id:
            await interaction.response.send_message(
                view=_build_notice_view(f"這個事件屬於 <@{self.interaction.user.id}>。"),
                ephemeral=True,
            )
            return

        choice = self.choices[int(self.values[0])]
        ctx    = action.ActionContext(interaction=interaction, choice=choice, region=self.region)
        result = action.resolve(ctx)
        view   = result.view or _build_notice_view(result.text)
        await interaction.response.send_message(view=view)


async def setup(bot: commands.Bot):
    await bot.add_cog(RollCog(bot))
