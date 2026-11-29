"""
探索功能模組，包含 /探索 指令與事件選項視圖元件。
"""
import discord
from discord import app_commands, ui
from discord.ext import commands

from data import REGIONS
from data.schema import Choice, Event
from data.schema.event_component import CHOICE
from lib import player, region, action


def _build_notice_view(message: str, title: str | None = None) -> ui.LayoutView:
    """建立僅包含文字提示的容器視圖"""
    container = ui.Container()

    if title:
        container.add_item(ui.TextDisplay(content=f"## {title}"))
        
    container.add_item(ui.TextDisplay(content=message))

    view = ui.LayoutView()
    view.add_item(container)
    return view


class ExploreCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="探索", description="探索目前所在的地區")
    async def explore(self, interaction: discord.Interaction):
        region_id = player.get_region(interaction.user.id)
        reg = REGIONS.get(region_id)
        if reg is None:
            await interaction.response.send_message(
                view=_build_notice_view("找不到你目前所在的地區資料。"),
                ephemeral=True,
            )
            return

        event = region.roll_event(reg.id)
        if event is None:
            await interaction.response.send_message(
                view=_build_notice_view("你在附近四處探索了一番，但暫時沒有發現特別的事件。", title=reg.name),
                ephemeral=True,
            )
            return

        await interaction.response.send_message(
            view=ExploreEventView(interaction.user.id, reg.name, event)
        )


class ExploreEventView(ui.LayoutView):
    """探索事件展示視圖"""

    def __init__(self, owner_id: int, region_name: str, event: Event):
        super().__init__(timeout=None)
        self.owner_id = owner_id
        self.region_name = region_name
        self.event = event

        container = ui.Container()
        container.add_item(ui.TextDisplay(content=f"## {region_name}"))
        container.add_item(ui.TextDisplay(content=event.text))

        choices = event.get(CHOICE) or ()
        if choices:
            container.add_item(ui.Separator())
            for choice in choices:
                container.add_item(
                    ui.Section(
                        choice.label,
                        accessory=ChoiceButton(owner_id, event.id, choice),
                    )
                )

        self.add_item(container)


class ChoiceButton(ui.Button):
    """探索事件選項按鈕"""

    def __init__(self, owner_id: int, event_id: str, choice: Choice):
        self.owner_id = owner_id
        self.event_id = event_id
        self.choice = choice

        super().__init__(
            label=choice.label,
            style=discord.ButtonStyle.secondary,
        )

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(
                view=_build_notice_view("這不是你的探索事件。"),
                ephemeral=True,
            )
            return

        # TODO: 依 self.choice.action 分派對應的事件處理邏輯
        ctx = action.ActionContext(player_id=self.owner_id, choice=self.choice)
        result = action.resolve(ctx)
        await interaction.response.send_message(
            view=_build_notice_view(result.text),
            ephemeral=True,
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(ExploreCog(bot))
