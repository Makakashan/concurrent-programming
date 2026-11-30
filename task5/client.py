import os
import sys
import time

import sysv_ipc

from common import IN_KEY, OUT_KEY

COUNT = 20     # how many times the same query is sent
INTERVAL = 1   # seconds between queries

if len(sys.argv) != 2:
    print("Użycie: python client.py SŁOWO")
    sys.exit(1)

word = sys.argv[1]
pid = os.getpid()

try:
    in_queue = sysv_ipc.MessageQueue(IN_KEY)
    out_queue = sysv_ipc.MessageQueue(OUT_KEY)
except sysv_ipc.ExistentialError:
    print("Serwer nie działa (brak kolejek)")
    sys.exit(1)

# send all queries first, so several of them sit in the server queue at once
for i in range(1, COUNT + 1):
    in_queue.send(word.encode(), True, pid)  # type = our PID
    print(f"[{pid}] wysłano {i}/{COUNT}: '{word}'")
    time.sleep(INTERVAL)

# only then collect the replies - only messages with type == our PID
for i in range(1, COUNT + 1):
    data, mtype = out_queue.receive(True, pid)
    print(f"[{pid}] odpowiedź {i}/{COUNT} (typ={mtype}): {data.decode()}")
