# fixed keys of the server's queues, known to every client
IN_KEY = 0x5001    # input queue: client -> server
OUT_KEY = 0x5002   # output queue: server -> clients (type = client PID)

STOP = "stop"      # magic word that shuts the server down
