from lexer import scan
from parser import Parser
from semantic import SemanticAnalyzer


class Result:
    def __init__(self, tokens, errors, symbols, semantic_ran):
        self.tokens = tokens
        self.errors = errors
        self.symbols = symbols
        self.semantic_ran = semantic_ran

    def status(self, phase):
        count = sum(1 for problem in self.errors if problem.phase == phase)
        return f"{count} error(s)" if count else "OK"

    def summary(self):
        semantic = self.status("Semantic") if self.semantic_ran else "skipped (fix the errors above first)"
        return (f"Lexical analysis:  {self.status('Lexical')}\n"
                f"Syntax analysis:   {self.status('Syntax')}\n"
                f"Semantic analysis: {semantic}")


def analyze(source):
    errors = []
    tokens = scan(source, errors)
    program = Parser(tokens, errors).parse()
    semantic_ran = not errors
    symbols = SemanticAnalyzer(errors).check(program) if semantic_ran else []
    return Result(tokens, errors, symbols, semantic_ran)
