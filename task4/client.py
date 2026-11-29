import os
import struct
import sys

SERVER_FIFO = "/tmp/serwer_fifo"

if len(sys.argv) != 2:
    print("Użycie: python client.py ID")
    sys.exit(1)

id_ = int(sys.argv[1])

# each client has its own queue (PID in the name => unique)
moja_fifo = f"/tmp/klient_{os.getpid()}"
os.mkfifo(moja_fifo)

# message: [length of rest][ID][path]
sciezka = moja_fifo.encode()
reszta = struct.pack("i", id_) + sciezka
komunikat = struct.pack("i", len(reszta)) + reszta

fd = os.open(SERVER_FIFO, os.O_WRONLY)
os.write(fd, komunikat)  # one write = whole message (atomic)
os.close(fd)
print(f"Wysłano zapytanie o ID={id_}, czekam na odpowiedź...")

# open() blocks until the server opens our queue for writing
fd = os.open(moja_fifo, os.O_RDONLY)
dlugosc = struct.unpack("i", os.read(fd, 4))[0]
odpowiedz = os.read(fd, dlugosc).decode()
os.close(fd)
os.unlink(moja_fifo)

print(f"Odpowiedź: {odpowiedz}")
