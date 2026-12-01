from nonebot.rule import ArgumentParser

canvas_parser = ArgumentParser("canvas")
canvas_parser.set_defaults(subcommand="user")
canvas_subparsers = canvas_parser.add_subparsers(dest="subcommand")
canvas_subparsers.add_parser("user", help="show the current Canvas user name and id")
