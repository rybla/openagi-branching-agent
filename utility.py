def extract_start_of_todo_index(msg: str) -> int | None:
    """Extracts the todo index from a "start todo" log message.

    The log message has the form "Start of todo {todo_index + 1}: {todo_description}" where N is the todo index as an integer.

    If the message does not match the expected form, then returns None.
    """
    prefix = "Start of todo "
    if not msg.startswith(prefix):
        return None

    colon_index = msg.find(":", len(prefix))
    if colon_index == -1:
        return None

    try:
        return int(msg[len(prefix) : colon_index]) - 1
    except ValueError:
        return None


def extract_end_of_todo_index(msg: str) -> int | None:
    """Extracts the todo index from a "end todo" log message.

    The log message has the form "End of todo {todo_index + 1}: {todo_description}" where N is the todo index as an integer.

    If the message does not match the expected form, then returns None.
    """
    prefix = "End of todo "
    if not msg.startswith(prefix):
        return None

    colon_index = msg.find(":", len(prefix))
    if colon_index == -1:
        return None

    try:
        return int(msg[len(prefix) : colon_index]) - 1
    except ValueError:
        return None


def find_first_key_for_value(v: str, d: dict[str, str]):
    """Finds the first key in the dictionary `d` that maps to the value `v`"""
    for key, value in d.items():
        if value == v:
            return key
    return None
