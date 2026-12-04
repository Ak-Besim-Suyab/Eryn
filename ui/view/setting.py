from typing import Callable

import discord
from discord import ui

from data.enums import AttributeName
from data.schema.race import ATTRIBUTES, ProfileOption
from ui.button import CHARACTER_BUTTON
from ui.view.confirm import ConfirmView
from ui.view.notice import NoticeView


def format_attributes(option: ProfileOption) -> str | None:
    """將角色選項的屬性修正整理為顯示文字，若無屬性修正則返回 None"""
    attr = option.get(ATTRIBUTES)
    if attr is None:
        return None

    lines = [
        f"- {attr_name.label}：{f'+{value}' if value > 0 else value}"
        for attr_name in AttributeName
        if hasattr(attr, attr_name.field)
        for value in (getattr(attr, attr_name.field),)
    ]
    return "-# 屬性修正\n" + "\n".join(lines) if lines else None


class OptionSettingView(ui.LayoutView):
    """通用角色選項（職業、種族等）列表選擇視圖"""

    title : str = "請選擇項目："
    label : str = "項目"

    def __init__(self):
        super().__init__(timeout=None)

        container = ui.Container()
        container.add_item(ui.TextDisplay(content=self.title))
        container.add_item(ui.Separator())

        options = self.get_options()
        if not options:
            container.add_item(ui.TextDisplay(content=f"> *目前沒有可選擇的{self.label}。*"))
        else:
            for option in options:
                text = f"{option.name}\n-# {option.outline}" if option.outline else option.name
                container.add_item(ui.Section(text, accessory=OptionInspectButton(self, option)))

        self.add_item(container)

    def get_options(self) -> list[ProfileOption]:
        raise NotImplementedError

    def apply_option(self, player_id: int, option_id: str) -> bool:
        raise NotImplementedError

    def build_detail_view(self, option: ProfileOption) -> "OptionDetailView":
        return OptionDetailView(
            option    = option,
            label     = self.label,
            on_apply  = self.apply_option,
            back_view = type(self),
        )


class OptionInspectButton(ui.Button):
    """開啟指定選項詳細資訊的按鈕"""

    def __init__(self, setting_view: OptionSettingView, option: ProfileOption):
        self.setting_view = setting_view
        self.option       = option
        super().__init__(label="查看", style=discord.ButtonStyle.secondary)

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.edit_message(view=self.setting_view.build_detail_view(self.option))


class OptionDetailView(ui.LayoutView):
    """單一角色選項的詳細資訊視圖，提供「選擇」與「返回」按鈕"""

    def __init__(
        self,
        option    : ProfileOption,
        label     : str,
        on_apply  : Callable[[int, str], bool],
        back_view : Callable[[], ui.LayoutView],
    ):
        super().__init__(timeout=None)
        self.option    = option
        self.label     = label
        self.on_apply  = on_apply
        self.back_view = back_view

        container = ui.Container()
        container.add_item(ui.TextDisplay(content=f"## {option.name}"))

        # 優先顯示 description，未填寫時再退回 outline
        content = (option.description or option.outline).strip()
        if content:
            container.add_item(ui.TextDisplay(content=content))

        attr_text = format_attributes(option)
        if attr_text:
            container.add_item(ui.Separator())
            container.add_item(ui.TextDisplay(content=attr_text))

        select_btn = ui.Button(label="選擇", style=discord.ButtonStyle.primary)
        back_btn   = ui.Button(label="返回", style=discord.ButtonStyle.secondary)

        select_btn.callback = self.on_select
        back_btn.callback   = self.on_back

        self.add_item(container)
        self.add_item(ui.ActionRow(select_btn, back_btn))

    async def on_select(self, interaction: discord.Interaction):
        confirm_view = ConfirmView(
            message    = f"確認要成為**{self.option.name}**嗎？",
            on_confirm = self.on_confirm,
            on_back    = self.on_back,
        )
        await interaction.response.edit_message(view=confirm_view)

    async def on_back(self, interaction: discord.Interaction):
        await interaction.response.edit_message(view=self.back_view())

    async def on_confirm(self, interaction: discord.Interaction):
        success = self.on_apply(interaction.user.id, self.option.id)
        if not success:
            await interaction.response.edit_message(view=NoticeView(f"設定{self.label}失敗，請稍後再試。"))
            return

        view = NoticeView(f"你已成功成為**{self.option.name}**！")
        view.add_item(ui.ActionRow(CHARACTER_BUTTON))
        await interaction.response.edit_message(view=view)
