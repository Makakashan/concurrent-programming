import os

from common import BUFFER, LOCKFILE, read_lines, wait_for_file, write_message

print(f"Serwer działa w {os.getcwd()}  (Ctrl+C kończy)")
while True:
    content = wait_for_file(BUFFER)
    os.unlink(BUFFER)
    reply_path, _, text = content.partition("\n")

    print(f"\n=== wiadomość od {reply_path} ===")
    print(text)
    print("=== odpowiedź (zakończ linią z samą kropką) ===")
    reply = "\n".join(read_lines())

    write_message(reply_path, reply)
    os.unlink(LOCKFILE)  # zasób wolny dla następnego klienta
    print("=== odpowiedź wysłana, lockfile usunięty ===")
