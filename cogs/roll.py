import random

from dataclasses import dataclass

import discord
from discord import app_commands, ui
from discord.ext import commands

from data import EVENTS, REGIONS
from data.schema import Choice, Event, Region
from data.schema.event import CHOICE
from lib import action, condition
from lib.util import dice, RollResult
from ui.button import RollResultButton
from ui.view import NoticeView

from datetime import timedelta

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
                view=NoticeView(
                    "你在附近四處探索了一番，但暫時沒有發現特別的事件。",
                    title=region.name,
                ),
                ephemeral=True,
            )
            return

        view = RollEventView(interaction, roll, region, event)
        response = await interaction.response.send_message(view=view)
        view.message = response.resource

class RollEventView(ui.LayoutView):
    def __init__(self, interaction: discord.Interaction, roll: RollResult, region: Region, event: Event, timeout: float = 30.0):
        super().__init__(timeout=timeout)

        self.interaction = interaction
        self.roll        = roll
        self.region      = region
        self.event       = event
        self.expires_at  = discord.utils.utcnow() + timedelta(seconds=timeout)

        self.message: discord.Message | None = None

        self.render()

    def render(self):
        container = ui.Container()

        if self.event.image:
            container.add_item(ui.MediaGallery().add_item(media=self.event.image))
            container.add_item(ui.Separator(spacing=discord.SeparatorSpacing.large))

        container.add_item(ui.TextDisplay(content=f"### {self.interaction.user.display_name}"))
        container.add_item(ui.Section(self.event.text, accessory=RollResultButton(self.roll)))
        container.add_item(ui.TextDisplay(content=f"-# 節點將在 {discord.utils.format_dt(self.expires_at, 'R')} 消失"))

        self.clear_items()
        self.add_item(container)

        choices = self.event.get(CHOICE) or ()
        if choices:
            self.add_item(
                ui.ActionRow(
                    ChoiceSelect(self.interaction, self.region, self.event, choices)
                )
            )

    async def on_timeout(self):
        if self.message is None:
            return

        try:
            await self.message.edit(view=NoticeView("這個節點已消失。", title="提示"))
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

        choice = self.choices[int(self.values[0])]

        # 檢查條件
        success, msg = condition.check_all(choice.requirements, interaction.user.id)
        if not success:
            await interaction.response.send_message(view=NoticeView(msg, title=interaction.user.display_name), ephemeral=True)
            return

        ctx    = action.ActionContext(interaction=interaction, choice=choice, region=self.region)
        result = action.resolve(ctx)
        view   = result.view or NoticeView(result.text)
        await interaction.response.send_message(view=view)


async def setup(bot: commands.Bot):
    await bot.add_cog(RollCog(bot))
