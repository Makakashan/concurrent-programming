import os
import sys

import sysv_ipc

from common import IN_KEY, STOP

# special client: sends the agreed word, the server removes both queues and exits
try:
    in_queue = sysv_ipc.MessageQueue(IN_KEY)
except sysv_ipc.ExistentialError:
    print("Serwer nie działa (brak kolejki)")
    sys.exit(1)

in_queue.send(STOP.encode(), True, os.getpid())
print("Wysłano polecenie zatrzymania serwera")
