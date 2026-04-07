from dataclasses import dataclass, field


@dataclass
class NavItem:
    label: str
    url_name: str
    icon: str = ''


class NavRegistry:
    def __init__(self):
        self._items: list[NavItem] = []

    def register(self, label: str, url_name: str, icon: str = ''):
        self._items.append(NavItem(label=label, url_name=url_name, icon=icon))

    def all(self) -> list[NavItem]:
        return list(self._items)


nav_registry = NavRegistry()
