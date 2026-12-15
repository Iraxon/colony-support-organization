from collections.abc import Callable, Iterable
from dataclasses import dataclass
from shutil import get_terminal_size
from time import sleep
from typing import NamedTuple

LINE_DELAY = 0.01


def clear_terminal() -> None:
    terminal_height = get_terminal_size()[1]
    print("\n".join(["" for _ in range(terminal_height)]))


def press_enter_to_continue() -> None:
    print()
    print("PRESS ENTER TO CONTINUE")
    input()
    clear_terminal()


def validated_input(
    prompt: str, predicate: Callable[[str], bool], user_input_prefix: str = "> "
) -> str:
    while True:
        print(prompt)
        raw_input = input(user_input_prefix)
        print()
        if predicate(raw_input):
            return raw_input
        print("INVALID, PLEASE TRY AGAIN")


def yes_no_input(prompt: str, user_input_prefix: str = "> ") -> bool:
    return (
        validated_input(
            prompt, lambda b: b in frozenset({"y", "n", "Y", "N"}), user_input_prefix
        ).upper()
        == "Y"
    )


type Choices[T] = tuple[ChoiceItem[T], ...]


class ChoiceItem[T](NamedTuple):
    key_index: str
    name: str
    item: T


@dataclass(frozen=True)
class ChoiceList[T]:
    choices: list[ChoiceItem[T]]

    def as_dict(self) -> dict[str, tuple[str, T]]:
        return {key: (name, item) for key, name, item in self.choices}


def list_choice_input[T](choices: dict[str, T]) -> T:
    keys = choices.keys()
    user_choice = validated_input("CHOOSE A LIST ITEM", lambda k: k in keys)
    return choices[user_choice]


def print_loading_ellipsis() -> None:
    sleep(1)
    print_line_sequence(LOADING_ELLIPSIS)


LOADING_ELLIPSIS = (".", "..", "...", "")


def print_line_sequence(
    line_sequence: Iterable[str | Iterable[str]], trailing_sleep: bool = True
) -> None:
    """
    Print a sequence of lines, one at a time, with a 1 second delay between each line. No delay is
    added for blank lines.

    The sequence may also contain tuples of lines, which will be printed together without a delay.

    If the sequence is empty, this function does nothing
    """
    i = iter(line_sequence)

    first = True

    for line in i:
        if not isinstance(line, str):
            for sub_line in line:
                print(sub_line)
        elif first:
            print(line)
        else:
            sleep_and_print_line(line)
        first = False
    if trailing_sleep:
        sleep(LINE_DELAY)


def sleep_and_print_line(line: str) -> None:
    if not line.isspace():
        sleep(LINE_DELAY)
    print(line)


if __name__ == "__main__":

    print_line_sequence(
        (
            "Line 1",
            "Line 2",
            "Line 3 with newline",
            "",
            ("Extra long", "line that", "prints at once"),
            "And that's all",
        )
    )
