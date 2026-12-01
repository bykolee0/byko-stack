import json


class Store:
    def __init__(self, path):
        self.path = path

    def get(self, number):
        return next(row for row in self._rows() if row["number"] == number)

    def set_wait(self, number, text):
        wait = None if text == "unknown" else int(text)
        if wait is not None and wait < 0:
            raise ValueError("wait cannot be negative")
        rows = self._rows()
        row = next(row for row in rows if row["number"] == number)
        row["wait"] = wait
        self.path.write_text(json.dumps(rows, ensure_ascii=False) + "\n")

    def _rows(self):
        return json.loads(self.path.read_text())
