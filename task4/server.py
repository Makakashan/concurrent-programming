import os
import signal
import struct
import sys
import time

SERVER_FIFO = "/tmp/serwer_fifo"   # shared input queue of the server
DELAY = 5                          # slowdown (seconds) - to test the queue

# static "database": ID -> surname
DATABASE = {
    1: "Kowalski",
    2: "Nowak",
    3: "Wisniewski",
    4: "Wojcik",
}


def shutdown(signum, frame):
    print("\nSIGUSR1 - koniec pracy serwera")
    os.unlink(SERVER_FIFO)
    sys.exit(0)


# part 2: ignore SIGHUP and SIGTERM, SIGUSR1 stops the server
signal.signal(signal.SIGHUP, signal.SIG_IGN)
signal.signal(signal.SIGTERM, signal.SIG_IGN)
signal.signal(signal.SIGUSR1, shutdown)

if not os.path.exists(SERVER_FIFO):
    os.mkfifo(SERVER_FIFO)

print(f"Serwer PID={os.getpid()}, kolejka {SERVER_FIFO}")
print(f"Zakończenie: kill -USR1 {os.getpid()}")

# open() blocks until the first client opens the queue for writing
fd_in = os.open(SERVER_FIFO, os.O_RDONLY)
# we also open the queue for writing ourselves - this way read() never returns
# EOF (when clients disconnect), it just blocks on an empty queue
fd_dummy = os.open(SERVER_FIFO, os.O_WRONLY)

while True:
    # header: 4 bytes = length of the rest of the message (blocking read)
    length = struct.unpack("i", os.read(fd_in, 4))[0]
    rest = os.read(fd_in, length)

    # rest = ID (4 bytes) + path to the client's queue
    id_ = struct.unpack("i", rest[:4])[0]
    path = rest[4:].decode()
    print(f"Zapytanie: ID={id_}, odpowiedź do {path}")

    time.sleep(DELAY)  # slowdown - so several requests wait in the queue

    reply = DATABASE.get(id_, "Nie ma").encode()
    message = struct.pack("i", len(reply)) + reply

    fd_out = os.open(path, os.O_WRONLY)
    os.write(fd_out, message)  # one write = whole message (atomic)
    os.close(fd_out)
    print(f"  wysłano: {reply.decode()}")
