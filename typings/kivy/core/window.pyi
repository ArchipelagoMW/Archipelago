from typing import Callable, ClassVar

from kivy.event import EventDispatcher


class WindowBase(EventDispatcher):
    width: ClassVar[int]  # readonly AliasProperty
    height: ClassVar[int]  # readonly AliasProperty
    mouse_pos: ClassVar[tuple[float, float]]

    @staticmethod
    def bind(**kwargs: Callable[..., None]) -> None: ...

    @staticmethod
    def unbind(**kwargs: Callable[..., object]) -> None: ...


class Window(WindowBase):
    ...
