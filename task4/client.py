import os
import struct
import sys

SERVER_FIFO = "/tmp/serwer_fifo"

if len(sys.argv) != 2:
    print("Użycie: python client.py ID")
    sys.exit(1)

id_ = int(sys.argv[1])

# each client has its own queue
my_fifo = f"/tmp/klient_{os.getpid()}"
os.mkfifo(my_fifo)

# message: [length of rest][ID][path]
path_bytes = my_fifo.encode()
rest = struct.pack("i", id_) + path_bytes
message = struct.pack("i", len(rest)) + rest

fd = os.open(SERVER_FIFO, os.O_WRONLY)
os.write(fd, message)  # one write = whole message
os.close(fd)
print(f"Wysłano zapytanie o ID={id_}, czekam na odpowiedź...")

# open() blocks until the server opens our queue for writing
fd = os.open(my_fifo, os.O_RDONLY)
length = struct.unpack("i", os.read(fd, 4))[0]
reply = os.read(fd, length).decode()
os.close(fd)
os.unlink(my_fifo)

print(f"Odpowiedź: {reply}")
