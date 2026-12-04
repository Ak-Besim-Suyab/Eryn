from data import RACES
from data.schema import Race
from lib import player
from ui.view.setting import OptionSettingView


class RaceSettingView(OptionSettingView):
    """種族選擇列表視圖"""

    title = "請選擇想要成為的種族："
    label = "種族"

    def get_options(self) -> list[Race]:
        return RACES.get_all()

    def apply_option(self, player_id: int, option_id: str) -> bool:
        return player.set_race(player_id, option_id)
