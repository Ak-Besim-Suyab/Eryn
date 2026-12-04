from typing import Awaitable, Callable

import discord
from discord import ui


class ConfirmView(ui.LayoutView):
    """通用確認視圖，提供「是」與「返回」按鈕"""

    def __init__(
        self,
        message    : str,
        on_confirm : Callable[[discord.Interaction], Awaitable[None]],
        on_back    : Callable[[discord.Interaction], Awaitable[None]],
        title      : str | None = None,
    ):
        super().__init__(timeout=None)

        confirm_btn = ui.Button(label="是",   style=discord.ButtonStyle.primary)
        back_btn    = ui.Button(label="返回", style=discord.ButtonStyle.secondary)

        confirm_btn.callback = on_confirm
        back_btn.callback    = on_back

        container = ui.Container()
        if title:
            container.add_item(ui.TextDisplay(content=f"## {title}"))
        container.add_item(ui.TextDisplay(content=message))

        self.add_item(container)
        self.add_item(ui.ActionRow(confirm_btn, back_btn))
