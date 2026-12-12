from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from typing import NamedTuple, Self


@dataclass(frozen=True)
class GameState:
    username: str
    day: int = 1
    """
    1-index
    """
    inbox: Sequence[InboxMessage] = ()
    known_entities: frozenset[str] = frozenset()
    unlocked_cmds: frozenset[Cmd] = frozenset()

    @staticmethod
    def day_one_start(username: str) -> GameState:
        return GameState(
            username,
            1,
            (InboxMessage("ORIENTATION", "START HERE, TYPE `READ 1`", ""),),
            frozenset(),
            frozenset((cmd_inbox, cmd_read, cmd_help)),
        )

    def next_day(self) -> GameState:
        new_day = self.day + 1
        return GameState(
            self.username, new_day, (), self.known_entities, self.unlocked_cmds
        )


class InboxMessage(NamedTuple):
    header: str
    desc: str
    body: str


@dataclass(frozen=True)
class CmdResult:
    valid: bool
    result: str

    @classmethod
    def success_of(cls, msg: str) -> Self:
        return cls(True, msg)

    @classmethod
    def failure_of(cls, msg: str) -> Self:
        return cls(False, msg)


@dataclass(frozen=True)
class Cmd:

    name: str
    help_string: str

    callback: Callable[[Iterable[str], GameState], CmdResult | None]

    def __call__(self, cmd: Iterable[str], game_state: GameState) -> CmdResult | None:
        return self.callback(cmd, game_state)


# def cmd_close(cmd: Iterable[str], game_state: GameState) -> CmdResult: ...


def show_inbox(game_state: GameState) -> str:
    inbox = game_state.inbox
    count = len(inbox)
    return (
        f"INBOX ({count})\n"  #
        f"{"\n".join(f"    [{i + 1}] {msg.header} :: {msg.desc}" for i, msg in enumerate(inbox))}"
    )


def cmd_inbox_inner(cmd: Iterable[str], game_state: GameState) -> CmdResult | None:
    match cmd:
        case ("inbox" | "i",):
            return CmdResult.success_of(show_inbox(game_state))
        case _:
            return None


cmd_inbox = Cmd("inbox", "inbox/i :: List all messages", cmd_inbox_inner)


def cmd_read_inner(cmd: Iterable[str], game_state: GameState) -> CmdResult | None:
    match cmd:
        case ("read" | "r" | "view" | "v", index):
            if index.isdigit():
                message_number = int(index)
                inbox = game_state.inbox
                if 0 < message_number <= len(inbox):
                    msg = inbox[message_number - 1]
                    return CmdResult.success_of(
                        f"{msg.header} :: {msg.desc}\n\n" f"{msg.body}"
                    )
                else:
                    return CmdResult.failure_of(
                        f"NO SUCH MESSAGE NUMBER: {message_number}"
                    )
            else:
                return CmdResult.failure_of(f"NOT A NUMBER: {index}")
        case _:
            return None


cmd_read = Cmd(
    "read",
    "read/r/view/v :: read <message_number|filename> :: Open a message or file",
    cmd_read_inner,
)


def show_cmds(game_state: GameState) -> str:
    return "COMMANDS\n" + "\n".join(
        sorted(f"    {cmd.name}" for cmd in game_state.unlocked_cmds)
    )


def cmd_help_inner(cmd: Iterable[str], game_state: GameState) -> CmdResult | None:
    match cmd:
        case ("help" | "h",):
            return CmdResult.success_of(show_cmds(game_state))
        case ("help" | "h", cmd_name):
            for unlocked_cmd in game_state.unlocked_cmds:
                if unlocked_cmd.name == cmd_name:
                    return CmdResult.success_of(unlocked_cmd.help_string)
            return CmdResult.failure_of(f"NO COMMAND {cmd_name}")
        case _:
            return None


cmd_help = Cmd(
    "help",
    "help/h :: help | help <command> :: List all commands, or display information about a specific command",
    cmd_help_inner,
)

## Original command specification

# close :: close <message_number> :: Dismiss a message from the inbox.
# context/ctx :: List all files provided by inbox messages.
# dispatch :: dispatch <unit> <location> :: Dispatch a response unit to a location.
# entities/es :: List all entity files you have access to.
# help/h :: help | help <command> :: List all commands, or display information about a specific command
# inbox/i :: List all messages
# read/r/view/v :: read <message_number|filename> :: Open a message or file
# rus :: View a list of available response units
# send/s :: send <filename> <recipient> :: Send a file to a recipient ID.
