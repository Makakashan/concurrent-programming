import os
import sys


def count_in_file(path, word):
    """Count `word` in `path`; every \\input{...} is handled by a forked child."""
    count = 0
    children = 0

    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if line.startswith("\\input{") and line.endswith("}"):
                name = line[len("\\input{"):-1]
                pid = os.fork()
                if pid == 0:
                    # child: scan the included file and return the result as exit code
                    os._exit(count_in_file(name, word))
                children += 1  # parent: don't wait yet, keep reading
            else:
                for w in line.split():
                    if w.strip(".,;:!?\"'()").lower() == word.lower():
                        count += 1

    # the whole file has been read -- now collect results from children
    for _ in range(children):
        _, status = os.wait()
        count += os.WEXITSTATUS(status)

    return count


if len(sys.argv) != 3:
    print("usage: python3 count.py <file> <word>")
    sys.exit(1)

print(count_in_file(sys.argv[1], sys.argv[2]))
