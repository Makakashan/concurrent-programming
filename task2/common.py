import time

ESC = "\x1b"            # znacznik końca tekstu
BUFFER = "bufor"        # bufor serwera (w katalogu roboczym serwera)
LOCKFILE = "lockfile"   # plik zamkowy (w katalogu roboczym serwera)


def read_lines():
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line == ".":
            break
        lines.append(line)
    return lines


def wait_for_file(path):
    while True:
        try:
            with open(path, encoding="utf-8") as f:
                content = f.read()
            if content.endswith(ESC):
                return content[:-1]
        except FileNotFoundError:
            pass
        time.sleep(0.5)


def write_message(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text + ESC)
