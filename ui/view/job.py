from data import JOBS
from data.schema import Job
from lib import player
from ui.view.setting import OptionSettingView


class JobSettingView(OptionSettingView):
    """職業選擇列表視圖"""

    title = "請選擇想要擔任的職業："
    label = "職業"

    def get_options(self) -> list[Job]:
        return JOBS.get_all()

    def apply_option(self, player_id: int, option_id: str) -> bool:
        return player.set_job(player_id, option_id)
