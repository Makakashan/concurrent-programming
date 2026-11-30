import os
import signal
import time

import sysv_ipc

from common import IN_KEY, OUT_KEY, STOP

DELAY = 2  # seconds before each reply - lets messages pile up in the queues

DICTIONARY = {
    "kot": "cat",
    "pies": "dog",
    "dom": "house",
    "drzewo": "tree",
    "woda": "water",
}

stop_requested = False


def handle_signal(signum, frame):
    # only set a flag - the blocking receive() is interrupted (EINTR) and the
    # main loop notices it and cleans up the queues
    global stop_requested
    stop_requested = True
    print(f"\nSygnał {signal.Signals(signum).name} - kończę pracę")


# part 2: Ctrl+C / kill PID stop the server gracefully (queues are removed)
signal.signal(signal.SIGINT, handle_signal)
signal.signal(signal.SIGTERM, handle_signal)

in_queue = sysv_ipc.MessageQueue(IN_KEY, sysv_ipc.IPC_CREAT)
out_queue = sysv_ipc.MessageQueue(OUT_KEY, sysv_ipc.IPC_CREAT)

print(f"Serwer PID={os.getpid()}, kolejki: wej={IN_KEY:#x}, wyj={OUT_KEY:#x}")
print(f"Zakończenie: python stop.py, Ctrl+C lub kill {os.getpid()}")

try:
    while not stop_requested:
        try:
            # type 0 = take the first message regardless of type
            data, pid = in_queue.receive(True, 0)
        except sysv_ipc.Error:
            continue  # interrupted by a signal - the loop condition decides
        word = data.decode().strip()

        if word == STOP:
            print(f"Otrzymano '{STOP}' od PID={pid} - kończę pracę")
            break

        print(f"PID={pid}: '{word}' (w kolejce czeka: {in_queue.current_messages})")
        time.sleep(DELAY)
        reply = DICTIONARY.get(word.lower(), "Nie znam takiego słowa")
        # reply goes to the shared output queue, type = client PID
        out_queue.send(reply.encode(), True, pid)
finally:
    for queue in (in_queue, out_queue):
        try:
            queue.remove()
        except sysv_ipc.ExistentialError:
            pass  # already removed (e.g. by ipcrm)
    print("Kolejki usunięte")
