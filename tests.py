import sys

from compiler import analyze

CASES = [
    ("Declarations and assignments", "num a = 1\ndec b\nb = a\nword w = \"hi\"\nbool f = true", "OK"),
    ("Arithmetic expressions", "num a = (2 + 3) * 4 % 5\ndec b = -a / 2.0", "OK"),
    ("Input and output", "word name\nget name\nshow \"hello \" + name", "OK"),
    ("Condition", "num a = 2\nwhen a > 1\n show a\nother\n show 0\ndone", "OK"),
    ("Loop", "num a = 3\nagain a > 0\n a = a - 1\ndone", "OK"),
    ("Unknown character", "num a = 5 @", "Lexical"),
    ("Bad number", "num a = 12abc", "Lexical"),
    ("Unclosed text", "word w = \"hi", "Lexical"),
    ("Missing done", "when true\n show 1", "Syntax"),
    ("Missing value", "num a =", "Syntax"),
    ("Missing parenthesis", "show (1 + 2", "Syntax"),
    ("Extra done", "show 1\ndone", "Syntax"),
    ("Undeclared variable", "show x", "Semantic"),
    ("Declared twice", "num a\nnum a", "Semantic"),
    ("Wrong type", "num a = \"five\"", "Semantic"),
    ("Invalid operation", "show \"a\" * 2", "Semantic"),
    ("Condition not boolean", "when 5\n show 1\ndone", "Semantic"),
    ("Used before value", "num a\nshow a", "Semantic"),
    ("Division by zero", "show 4 / 0", "Semantic"),
]


def main():
    failed = 0
    for name, code, expected in CASES:
        result = analyze(code)
        got = result.errors[0].phase if result.errors else "OK"
        passed = got == expected
        failed += not passed
        print(f"{'PASS' if passed else 'FAIL'}  {name:<30} expected {expected:<8} got {got}")
        for problem in result.errors:
            print("       ", problem)
    print(f"{len(CASES) - failed}/{len(CASES)} tests passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
