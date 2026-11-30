from models import Player

Player.update(region="void").where(Player.id == 1184440057596235817).execute()