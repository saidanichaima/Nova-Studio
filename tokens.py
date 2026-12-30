from collections import namedtuple

Token = namedtuple("Token", "kind text line column")


class Problem(namedtuple("Problem", "phase line column message")):
    def __str__(self):
        return f"{self.phase} error, line {self.line}, column {self.column}: {self.message}"
