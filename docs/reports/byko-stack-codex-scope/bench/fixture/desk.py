import json
import sys
from pathlib import Path

import display
import partner
import records


def main(argv):
    path, action, number, *arguments = argv
    store = records.Store(Path(path))
    if action == "set":
        value, = arguments
        store.set_wait(number, value)
        return
    row = store.get(number)
    if action == "ticket":
        print(display.ticket(row))
    elif action == "board":
        print(display.board(row))
    elif action == "export":
        print(json.dumps(partner.encode(row), ensure_ascii=False))
    else:
        raise ValueError(f"unknown action: {action}")


if __name__ == "__main__":
    main(sys.argv[1:])
