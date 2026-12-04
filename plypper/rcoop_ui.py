"""Public factories for the RCOOP SCREEN and MENU modules."""

from functools import partial

from .rcoop_screen import SCREEN, function_key_demo
from .rcoop_menu import MENU

RCOOP_UI_FUNCTIONS = {name: partial(create, name=name) for name, create in (SCREEN | MENU).items()}
RCOOP_UI_FUNCTIONS["_FKEYS"] = function_key_demo
