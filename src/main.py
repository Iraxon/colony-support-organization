from time import sleep

from game_state import GameState, cmds, show_cmds, show_inbox
from terminal_utils import (
    LOADING_ELLIPSIS,
    clear_terminal,
    press_enter_to_continue,
    print_line_sequence,
    validated_input,
)


def intro() -> str:
    """
    Play the intro and return the user's
    username
    """

    clear_terminal()
    print_line_sequence(
        (
            "",
            (
                "========================================================================",
                " ▄▄▄▄▄▄▄  ▄▄▄▄▄▄▄   ▄▄▄▄▄       ▄▄▄▄    ▄▄▄▄▄▄▄  ▄▄▄▄▄▄▄  ▄▄▄▄▄  ▄▄▄▄▄▄▄ ",
                "███▀▀▀▀▀ █████▀▀▀ ▄███████▄   ▄██▀▀██▄ ███▀▀▀▀▀ ███▀▀▀▀▀   ███  █████▀▀▀",
                "███       ▀████▄  ███   ███   ███  ███ ███▄▄    ███        ███   ▀████▄ ",
                "███         ▀████ ███▄▄▄███   ███▀▀███ ███      ███  ███▀  ███     ▀████",
                "▀███████ ███████▀  ▀█████▀    ███  ███ ▀███████ ▀██████▀  ▄███▄ ███████▀",
                "========================================================================",
            ),
            "",
            "AEGIS v1.0.0",
            "(C) CSO 2056",
            "",
            "WELCOME OPERATOR",
        )
    )

    username = validated_input("PLEASE ENTER USERNAME", lambda u: u.isalnum())
    sleep(1)

    print_line_sequence(
        (
            "CHECKING DEVICE PASSKEY",
            *LOADING_ELLIPSIS,
            "DEVICE PASSKEY ACCEPTED",
            f"WELCOME {username}",
        )
    )
    press_enter_to_continue()

    return username


def main() -> None:
    username = intro()
    cmd_loop(GameState.day_one_start(username))


def cmd_loop(game_state: GameState) -> None:
    print_line_sequence(
        (*show_cmds(game_state).splitlines(), "", *show_inbox(game_state).splitlines())
    )
    while True:
        print()
        user_cmd = input("> ").lower().split()
        output = None
        for cmd in game_state.unlocked_cmds:
            output = cmds[cmd].function(user_cmd, game_state)
            if output is not None:
                break
        if output is None:
            print(f'INVALID COMMAND "{" ".join(user_cmd)}"')
        else:
            new_state = output.new_state
            game_state = new_state if new_state is not None else game_state
            print_line_sequence(output.result.splitlines())


main()

# username = intro()
# tasks = (("RECORD WEATHER DATA", weather_task),)
# while True:
#     # Main menu
#     print_line_sequence(
#         (
#             "TO-DO:",
#             "",
#             *(
#                 f"{i + 1} :: {task_description}"
#                 for i, (task_description, _) in enumerate(tasks)
#             ),
#             "",
#         )
#     )
#     task_index = (
#         int(
#             validated_input(
#                 "ENTER A TASK NUMBER TO PROCEED",
#                 lambda s: len(s) == 1 and s.isnumeric() and 0 < int(s) <= len(tasks),
#             )
#         )
#         - 1
#     )
#     sleep(1)
#     print("TASK SELECTED")
#     sleep(1)
#     print("CONNECTING")
#     print_loading_ellipsis()
#     print("CONNECTED")
#     press_enter_to_continue()

#     _, task_subroutine = tasks[task_index]
#     task_subroutine()
