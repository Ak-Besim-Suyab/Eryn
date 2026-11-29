from models import ItemStack

ItemStack.delete().where(ItemStack.item_id == "wooden_crate", ItemStack.player == 1184440057596235817).execute()
ItemStack.delete().where(ItemStack.item_id == "bass").execute()