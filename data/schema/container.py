from dataclasses import dataclass, field


@dataclass
class Text:
    type: str = "text"
    content: str = ""


@dataclass
class Separator:
    type    : str  = "separator"
    size    : str  = "large"
    visible : bool = True


@dataclass
class Thumbnail:
    type: str = "thumbnail"
    media: str = ""


@dataclass
class Button:
    type      : str        = "button"
    style     : str        = "primary"
    label     : str | None = None
    emoji     : str | None = None
    url       : str | None = None
    custom_id : str | None = None
    callback  : str        = "on_interaction"


@dataclass
class SelectOption:
    label       : str | None = None
    description : str | None = None
    emoji       : str | None = None
    value       : str | None = None


@dataclass
class Select:
    type        : str                = "select"
    placeholder : str | None         = None
    min_values  : int                = 1
    max_values  : int                = 1
    custom_id   : str | None         = None
    callback    : str | None         = None
    options     : list[SelectOption] = field(default_factory=list)

    def __post_init__(self):
        if self.options and isinstance(self.options, list) and isinstance(self.options[0], dict):
            self.options = [SelectOption(**o) for o in self.options]


@dataclass
class MediaGalleryItem:
    media       : str
    description : str | None = None
    spoiler     : bool       = False


@dataclass
class MediaGallery:
    type  : str                    = "media_gallery"
    items : list[MediaGalleryItem] = field(default_factory=list)

    def __post_init__(self):
        if self.items and isinstance(self.items, list):
            for index, data in enumerate(self.items):
                if not isinstance(data, dict):
                    raise ValueError(f"components[{index}] 的資料必須為字典類型, 收到錯誤類型: {type(data)}")

                self.items[index] = MediaGalleryItem(**data)


@dataclass
class ActionRow:
    type       : str                   = "action_row"
    components : list[Button | Select] = field(default_factory=list)

    def __post_init__(self):
        if self.components and isinstance(self.components, list):
            for index, data in enumerate(self.components):
                if not isinstance(data, dict):
                    raise ValueError(f"components[{index}] 的資料必須為字典類型, 收到錯誤類型: {type(data)}")

                type_name = data.get("type")
                match type_name:
                    case "button":
                        self.components[index] = Button(**data)
                    case "select":
                        self.components[index] = Select(**data)
                    case _:
                        raise ValueError(f"components[{index}] 收到不支援的元件類型: '{type_name}'")


@dataclass
class Section:
    type      : str                           = "section"
    content   : str                           = ""
    accessory : Button | Thumbnail | dict | None = None

    def __post_init__(self):
        if self.accessory and isinstance(self.accessory, dict):
            type_name = self.accessory.get("type")
            match type_name:
                case "button":
                    self.accessory = Button(**self.accessory)
                case "thumbnail":
                    self.accessory = Thumbnail(**self.accessory)
                case _:
                    raise ValueError(f"accessory 的資料格式必須為 button 或 thumbnail, 收到錯誤類型: {type_name}")


@dataclass
class Container:
    accent_color : int  = 0
    items        : list = field(default_factory=list)

    def __post_init__(self):
        """將 items 中的字典資料轉換為對應的物件實例"""
        if self.items and isinstance(self.items, list):
            for index, item in enumerate(self.items):
                if not isinstance(item, dict):
                    raise ValueError(f"items[{index}] 的資料必須為字典類型, 收到錯誤類型: {type(item)}")

                type_name = item.get("type")
                match type_name:
                    case "text":
                        self.items[index] = Text(**item)
                    case "separator":
                        self.items[index] = Separator(**item)
                    case "section":
                        self.items[index] = Section(**item)
                    case "action_row":
                        self.items[index] = ActionRow(**item)
                    case "select":
                        self.items[index] = Select(**item)
                    case "media_gallery":
                        self.items[index] = MediaGallery(**item)
                    case _:
                        raise ValueError(f"items[{index}] 收到不支援的元件類型: '{type_name}'")
