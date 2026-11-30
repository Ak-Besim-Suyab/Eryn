import discord

from lib.util import RollResult

CHARACTER_BUTTON      = discord.ui.Button(style=discord.ButtonStyle.secondary, label="查看角色卡", custom_id="character_tab")
RESOURCE_BUTTON       = discord.ui.Button(style=discord.ButtonStyle.secondary, label="查看資源",   custom_id="resource_tab")
INVENTORY_BUTTON      = discord.ui.Button(style=discord.ButtonStyle.secondary, label="查看背包",   custom_id="inventory")
MAP_GUIDE_BUTTON      = discord.ui.Button(style=discord.ButtonStyle.secondary, label="查看說明",   url="https://suyab42.notion.site/World-Map-41c66f39eca68088b58af76c598047c4")
BUILDING_GUIDE_BUTTON = discord.ui.Button(style=discord.ButtonStyle.secondary, label="查看說明",   url="https://suyab42.notion.site/Building-41f66f39eca680f7a65dc7e2eb9b80af")


class RollResultButton(discord.ui.Button):
    """顯示擲骰結果總和的按鈕，點擊後以臨時訊息顯示檢定詳情"""

    def __init__(self, result: RollResult):
        self.result = result
        super().__init__(
            label=str(result.total),
            style=discord.ButtonStyle.secondary,
            emoji="🎲",
        )

    async def callback(self, interaction: discord.Interaction):
        modifier = f"{self.result.modifier:+d}" if self.result.modifier else "0"
        lines = [
            f"**擲骰結果**：{self.result.roll}",
            f"**補正值**：{modifier}",
            f"**總和**：{self.result.total}（難度 {self.result.difficulty}）",
            f"**判定**：{self.result.outcome.label}",
        ]
        container = discord.ui.Container()
        container.add_item(discord.ui.TextDisplay(content="\n".join(lines)))

        view = discord.ui.LayoutView()
        view.add_item(container)
        await interaction.response.send_message(view=view, ephemeral=True)