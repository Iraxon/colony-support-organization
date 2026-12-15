from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, replace
from enum import StrEnum
from typing import NamedTuple, Self


@dataclass(frozen=True)
class GameState:
    username: str
    day: int
    """
    Starts at 1
    """
    inbox: Sequence[InboxMessage]
    files: dict[str, CSOFile]
    known_entities: frozenset[str]
    unlocked_cmds: frozenset[Cmd]

    @staticmethod
    def day_one_start(username: str) -> GameState:
        return GameState(
            username,
            1,
            (orientation_message(username),),
            {},
            frozenset(),
            frozenset((Cmd.INBOX, Cmd.READ, Cmd.HELP)),
        )

    def mark_message_read(self, message_number: int) -> GameState:
        """
        Message_number is 1-index
        """

        new_inbox = tuple(
            msg.mark_read() if i + 1 == message_number else msg
            for i, msg in enumerate(self.inbox)
        )

        return replace(self, inbox=new_inbox)

    def add_messages(self, *msgs: InboxMessage) -> GameState:
        return replace(self, inbox=(*self.inbox, *msgs))

    def add_files(self, *files: CSOFile) -> GameState:
        new_files = self.files.copy()
        new_files.update({file.handle: file for file in files})
        return replace(self, files=new_files)

    def add_commands(self, *cmds: str) -> GameState:
        return replace(self, unlocked_cmds=frozenset((*self.unlocked_cmds, *cmds)))

    def next_day(self) -> GameState:
        return replace(
            self,
            day=self.day + 1,
            inbox=(),
            files={
                handle: file for handle, file in self.files.items() if file.is_permanent
            },
        )


class InboxMessage(NamedTuple):
    header: str
    desc: str
    body: str

    on_first_read: Callable[[GameState], GameState] | None = None
    read: bool = False

    def mark_read(self) -> Self:
        return self._replace(read=True)


def orientation_message(username: str) -> InboxMessage:
    return InboxMessage(
        "ORIENTATION",
        "START HERE, TYPE `read 1`",
        "\n".join(
            (
                f"WELCOME {username}",
                "",
                "THE CSO GREATLY VALUES YOUR CONTRIBUTION TO OUR VITAL WORK.",
                "THIS ORIENTATION WILL SERVE TO FAMILIARIZE YOU WITH THE",
                "FUNCTION AND USAGE OF THE CSO AEGIS TERMINAL.",
                "",
                "AFTER READING THIS MESSAGE, YOU WILL RECEIVE THE DAILY WEATHER",
                "MESSAGE AND ACCESS TO THE COMMANDS REQUIRED TO RESPOND TO IT.",
                "",
                "USE `inbox` TO SEE THE NEW MESSAGE AND `read 2` TO READ IT." "",
                "",
                "USE `help` TO SEE ALL COMMANDS AT ANY TIME. USE `help <command>`",
                "TO SEE INFORMATION ABOUT A COMMAND.",
                "",
                "--CSO OFFICE OF RECRUITMENT",
            )
        ),
        orientation_message_on_first_read,
    )


def orientation_message_on_first_read(game_state: GameState) -> GameState:
    return game_state.add_messages(WEATHER_ORIENTATION_MESSAGE)


WEATHER_ORIENTATION_MESSAGE = InboxMessage(
    "WEATHER",
    "DOWNLOAD WEATHER DATA FOR MDEPT",
    "\n".join(
        (
            "WELCOME NEW OPERATOR",
            "",
            "EVERY DAY, WE WILL CONTACT YOU TO RETRIEVE THE COMBINED WEATHER DATA",
            "FROM ALL THE COLONIES WORKING WITH THE CSO.",
            "",
            "WE HAVE GIVEN YOU ACCESS TO THE COMMANDS `files`, `download`, and `send`.",
            "PLEASE TAKE A MOMENT TO USE `help` TO SEE WHAT THEY DO.",
            "",
            "ONCE FAIMILIAR, PROCEED AS FOLLOWS:",
            "",
            "- DOWNLOAD THE WEATHER DATA FROM CSONET USING `download`",
            "- CAREFULLY INSPECT THE METADATA FOR ANY SIGNS OF INFOHAZARD CONTAMINATION",
            "- IF THERE ARE NONE, FORWARD THE FILE TO US WITH `send`",
            "",
            "THANK YOU FOR YOUR WORK",
            "",
            "--CSO DEPARTMENT OF METEOROLOGY",
        )
    ),
)


def weather_orientation_message_on_first_read(game_state: GameState) -> GameState:
    return game_state.add_files(WEATHER_FILE).add_commands(
        Cmd.FILES, Cmd.DOWNLOAD, Cmd.SEND
    )


@dataclass(frozen=True)
class CSOFile:

    handle: str
    downloaded: bool
    """
    If false, the user must use the download command
    before doing anything with the file
    """

    is_permanent: bool
    """
    If this is False, the file is removed from the
    game state after the end of the day. This should
    be used for temporary files like weather.dat
    """

    metadata: str | None = None
    """
    If present and not empty, the user will see
    this information when downloading the file
    """

    # view_content: str | None = None
    # """
    # If None, the user does not have permission
    # to view the file (and will be told it is not relevant
    # to the player's job)
    # """


WEATHER_FILE = CSOFile(
    "weather.dat",
    False,
    False,
    "CONTRIBUTING COLONIES: 35\nDATA SIZE: 17 KB",
)


@dataclass(frozen=True)
class CmdResult:
    valid: bool
    result: str
    new_state: GameState | None = None

    @classmethod
    def success_of(cls, msg: str, new_state: GameState | None = None) -> Self:
        return cls(True, msg, new_state)

    @classmethod
    def failure_of(cls, msg: str) -> Self:
        return cls(False, msg)


# @dataclass(frozen=True)
# class Cmd:

#     name: str
#     help_string: str

#     callback: Callable[[Iterable[str], GameState], CmdResult | None]

#     def __call__(self, cmd: Iterable[str], game_state: GameState) -> CmdResult | None:
#         return self.callback(cmd, game_state)


# def cmd_close(cmd: Iterable[str], game_state: GameState) -> CmdResult: ...


def cmd_inbox_inner(cmd: Iterable[str], game_state: GameState) -> CmdResult | None:
    match cmd:
        case ("inbox" | "i",):
            return CmdResult.success_of(show_inbox(game_state))
        case _:
            return None


def show_inbox(game_state: GameState) -> str:
    inbox = game_state.inbox
    count = len(inbox)
    return f"INBOX ({count})\n" + "\n".join(
        f"    [{i + 1}]{"*" if not msg.read else ""} {msg.header} :: {msg.desc}"
        for i, msg in enumerate(inbox)
    )


def cmd_read_inner(cmd: Iterable[str], game_state: GameState) -> CmdResult | None:
    match cmd:
        case ("read" | "r" | "view" | "v", index):
            if index.isdigit():
                message_number = int(index)
                inbox = game_state.inbox
                if 0 < message_number <= len(inbox):
                    msg = inbox[message_number - 1]
                    first_read = not msg.read
                    on_first_read = msg.on_first_read

                    new_state: GameState | None
                    if first_read:
                        new_state = (
                            on_first_read(game_state)
                            if on_first_read is not None
                            else game_state
                        ).mark_message_read(message_number)
                    else:
                        new_state = None

                    return CmdResult.success_of(
                        f"{msg.header} :: {msg.desc}\n\n" f"{msg.body}", new_state
                    )
                else:
                    return CmdResult.failure_of(
                        f"NO SUCH MESSAGE NUMBER: {message_number}"
                    )
            else:
                return CmdResult.failure_of(f"NOT A NUMBER: {index}")
        case _:
            return None


def show_cmds(game_state: GameState) -> str:
    return (
        "COMMANDS\n"
        + "\n".join(sorted(f"    {cmd.name}" for cmd in game_state.unlocked_cmds))
        + "\nDO `help <cmd>` FOR INFORMATION ABOUT A SPECIFIC COMMAND"
    )


def cmd_help_inner(cmd: Iterable[str], game_state: GameState) -> CmdResult | None:
    match cmd:
        case ("help" | "h",):
            return CmdResult.success_of(show_cmds(game_state))
        case ("help" | "h", query):
            for unlocked_cmd in game_state.unlocked_cmds:
                if unlocked_cmd == query:
                    return CmdResult.success_of(cmds[unlocked_cmd].help_string)
            return CmdResult.failure_of(f'NO COMMAND "{query}"')
        case _:
            return None


def cmd_download_inner(cmd: Iterable[str], game_state: GameState) -> CmdResult | None:
    match cmd:
        case ("download" | "pull", download_name):
            files = game_state.files
            if download_name in files.keys():
                file = files[download_name]
                if file.downloaded:
                    return CmdResult.failure_of(
                        f"FILE {download_name} ALREADY DOWNLOADED"
                    )
                else:
                    new_file = replace(file, downloaded=True)
                    new_files = files.copy()
                    new_files[download_name] = new_file

                    new_state = replace(game_state, files=new_files)

                    metadata: str | None = new_file.metadata

                    if metadata is None:
                        return CmdResult.success_of(
                            f"FILE {download_name} DOWNLOADED", new_state
                        )
                    else:
                        return CmdResult.success_of(
                            f"FILE {download_name} DOWNLOADED\n{metadata}", new_state
                        )
            else:
                return CmdResult.failure_of(f"NO FILE {download_name}")
        case _:
            return None


def show_files(game_state: GameState) -> str:

    names_and_files = sorted(game_state.files.items())

    local_files = sorted(name for name, file in names_and_files if file.downloaded)
    downloadable_files = sorted(
        name for name, file in names_and_files if not file.downloaded
    )

    return (
        f"LOCAL FILES ({len(local_files)})\n"
        + "\n".join(f"    {name}" for name in local_files)
        + (
            (
                "DOWNLOADABLE FROM CSONET\n"
                + "\n".join(f"    {name}" for name in downloadable_files)
            )
            if len(downloadable_files) > 0
            else ""
        )
    )


def cmd_files(cmd: Iterable[str], game_state: GameState) -> CmdResult | None:
    match cmd:
        case ("files",):
            return CmdResult.success_of(show_files(game_state))
        case _:
            return None


def cmd_send_inner(cmd: Iterable[str], game_state: GameState) -> CmdResult | None:
    match cmd:
        case ("send", file, recipient):
            return CmdResult.failure_of("SEND NOT IMPLEMENTED")
        case _:
            return None


class Cmd(StrEnum):
    DOWNLOAD = "download"
    FILES = "files"
    HELP = "help"
    INBOX = "inbox"
    READ = "read"
    SEND = "send"


class CmdSpec(NamedTuple):
    help_string: str
    function: Callable[[Iterable[str], GameState], CmdResult | None]


cmds: dict[str, CmdSpec] = {
    Cmd.DOWNLOAD: CmdSpec(
        "download/pull :: download <file> :: Download a file (use 'files' to see downloadable files)",
        cmd_download_inner,
    ),
    Cmd.FILES: CmdSpec(
        "files :: See a list of files on this device or downloadable from CSONet",
        cmd_files,
    ),
    Cmd.HELP: CmdSpec(
        "help/h :: help | help <command> :: List all commands, or display information about a specific command",
        cmd_help_inner,
    ),
    Cmd.INBOX: CmdSpec("inbox/i :: List all messages", cmd_inbox_inner),
    Cmd.READ: CmdSpec(
        "read/r/view/v :: read <message_number|filename> :: Open a message or file",
        cmd_read_inner,
    ),
    Cmd.SEND: CmdSpec(
        "send/s :: send <filename> <recipient> :: Send a file to a recipient; clients requesting files will provide their recipient ID in their messages",
        cmd_send_inner,
    ),
}

## Original command specification

# close :: close <message_number> :: Dismiss a message from the inbox.
# dispatch :: dispatch <unit> <location> :: Dispatch a response unit to a location.
# entities/es :: List all entity files you have access to.
# help/h :: help | help <command> :: List all commands, or display information about a specific command
# rus :: View a list of available response units
# send/s :: send <filename> <recipient> :: Send a file to a recipient ID.
