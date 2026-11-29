import os
import signal
import struct
import sys
import time

SERVER_FIFO = "/tmp/serwer_fifo"   # shared input queue of the server
DELAY = 5                          # slowdown (seconds) - to test the queue

# static "database": ID -> surname
BAZA = {
    1: "Kowalski",
    2: "Nowak",
    3: "Wisniewski",
    4: "Wojcik",
}


def koniec(signum, frame):
    print("\nSIGUSR1 - koniec pracy serwera")
    os.unlink(SERVER_FIFO)
    sys.exit(0)


# part 2: ignore SIGHUP and SIGTERM, SIGUSR1 stops the server
signal.signal(signal.SIGHUP, signal.SIG_IGN)
signal.signal(signal.SIGTERM, signal.SIG_IGN)
signal.signal(signal.SIGUSR1, koniec)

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
    dlugosc = struct.unpack("i", os.read(fd_in, 4))[0]
    reszta = os.read(fd_in, dlugosc)

    # rest = ID (4 bytes) + path to the client's queue
    id_ = struct.unpack("i", reszta[:4])[0]
    sciezka = reszta[4:].decode()
    print(f"Zapytanie: ID={id_}, odpowiedź do {sciezka}")

    time.sleep(DELAY)  # slowdown - so several requests wait in the queue

    odpowiedz = BAZA.get(id_, "Nie ma").encode()
    komunikat = struct.pack("i", len(odpowiedz)) + odpowiedz

    fd_out = os.open(sciezka, os.O_WRONLY)
    os.write(fd_out, komunikat)  # one write = whole message (atomic)
    os.close(fd_out)
    print(f"  wysłano: {odpowiedz.decode()}")
