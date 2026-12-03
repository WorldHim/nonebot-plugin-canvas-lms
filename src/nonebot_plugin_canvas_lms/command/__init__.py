import importlib


def setup() -> None:
    """命令注册。"""
    importlib.import_module("nonebot_plugin_canvas_lms.command.dispatcher")
