from discord import ui

class NoticeView(ui.LayoutView):
    """僅包含文字提示的容器視圖"""

    def __init__(self, message: str, title: str | None = None):
        super().__init__()

        container = ui.Container()

        if title:
            container.add_item(ui.TextDisplay(content=f"## {title}"))

        container.add_item(ui.TextDisplay(content=message))

        self.add_item(container)