import discord

from data import ROLES

from lib import role

class RoleSelect(discord.ui.Select):
    def __init__(self, custom_id: str, placeholder: str = "選擇想套用的身分組", **filters):
        
        roles = ROLES.find(**filters)
        if not roles:
            raise ValueError(f"找不到符合條件 {filters} 的身分組，無法建立選單")

        options = [
            discord.SelectOption(label=r.display_name, emoji=r.emoji, value=str(r.id))
            for r in roles
        ]

        super().__init__(
            placeholder=placeholder,
            custom_id=custom_id,
            options=options,
        )

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)

        if not isinstance(interaction.user, discord.Member):
            await interaction.followup.send("❌ 此功能僅限在伺服器中使用！", ephemeral=True)
            return

        raw_value = self.values[0]
        if raw_value.isdigit():
            role_id = int(raw_value)
        else:
            # 相容頻道中尚未重發的舊版持久化面板（選項 value 為 display_name）
            matched = ROLES.find(display_name=raw_value)
            if not matched:
                await interaction.followup.send("❌ 發生錯誤，找不到身分組資料！", ephemeral=True)
                return
            role_id = matched[0].id

        message = await role.switch(interaction.user, role_id)
        await interaction.followup.send(message, ephemeral=True)
