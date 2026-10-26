import errno
import os
import sys
import time

from common import BUFFER, LOCKFILE, read_lines, wait_for_file, write_message

# użycie: python3 client.py [katalog_serwera] [plik_odpowiedzi]
server_dir = sys.argv[1] if len(sys.argv) > 1 else "."
reply_path = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else f"odp_{os.getpid()}")
lock_path = os.path.join(server_dir, LOCKFILE)
buffer_path = os.path.join(server_dir, BUFFER)

print("Wpisz wiadomość (zakończ linią z samą kropką):")
text = "\n".join(read_lines())

# sprawdzenie i utworzenie pliku zamkowego w jednej, niepodzielnej operacji
while True:
    try:
        fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_RDWR)
        break
    except OSError as e:
        if e.errno != errno.EEXIST:
            raise
        print("Serwer zajęty, proszę czekać")
        time.sleep(3)
os.close(fd)

if os.path.exists(reply_path):
    os.unlink(reply_path)
write_message(buffer_path, reply_path + "\n" + text)

print("Wysłano, czekam na odpowiedź...")
reply = wait_for_file(reply_path)
os.unlink(reply_path)
print("=== odpowiedź serwera ===")
print(reply)
