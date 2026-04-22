import socket
import threading

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024


class State:
    def __init__(self):
        self.data = {}
        self.lock = threading.Lock()

    def add(self, key, value):
        with self.lock:
            self.data[key] = value
            return "OK - record add"

    def get(self, key):
        with self.lock:
            return self.data.get(key, None)

    def remove(self, key):
        with self.lock:
            if key in self.data:
                del self.data[key]
                return "OK value deleted"
            return "ERROR invalid key"

    def list_all(self):
        with self.lock:
            if not self.data:
                return "DATA|"
            items = [f"{k}={v}" for k, v in self.data.items()]
            return "DATA|" + ",".join(items)

    def count(self):
        with self.lock:
            return len(self.data)

    def clear(self):
        with self.lock:
            self.data.clear()
            return "all data deleted"

    def update(self, key, value):
        with self.lock:
            if key in self.data:
                self.data[key] = value
                return "Data updated"
            return "ERROR invalid key"

    def pop(self, key):
        with self.lock:
            if key in self.data:
                value = self.data.pop(key)
                return f"DATA {value}"
            return "ERROR invalid key"


state = State()


def process_command(command):
    parts = command.strip().split()

    if not parts:
        return "ERROR unknown command"

    cmd = parts[0].upper()

    if cmd == "QUIT":
        return "QUIT"

    if cmd == "LIST":
        return state.list_all()

    if cmd == "COUNT":
        return f"DATA {state.count()}"

    if cmd == "CLEAR":
        return state.clear()

    if len(parts) < 2:
        return "ERROR invalid command format"

    key = parts[1]

    if cmd == "ADD":
        if len(parts) < 3:
            return "ERROR missing value"
        value = " ".join(parts[2:])
        return state.add(key, value)

    elif cmd == "GET":
        value = state.get(key)
        if value is None:
            return "ERROR invalid key"
        return f"DATA {value}"

    elif cmd == "REMOVE":
        return state.remove(key)

    elif cmd == "UPDATE":
        if len(parts) < 3:
            return "ERROR missing value"
        value = " ".join(parts[2:])
        return state.update(key, value)

    elif cmd == "POP":
        return state.pop(key)

    else:
        return "ERROR unknown command"


def send_full_message(client_socket, message):
    response = f"{len(message)} {message}"
    client_socket.sendall(response.encode("utf-8"))


def handle_client(client_socket, addr):
    print(f"[SERVER] Client conectat: {addr}")

    with client_socket:
        while True:
            try:
                data = client_socket.recv(BUFFER_SIZE)

                if not data:
                    print(f"[SERVER] Client deconectat: {addr}")
                    break

                command = data.decode("utf-8").strip()
                print(f"[SERVER] Comanda primita de la {addr}: {command}")

                response = process_command(command)

                if response == "QUIT":
                    send_full_message(client_socket, "Connection closed")
                    print(f"[SERVER] Client a cerut inchiderea: {addr}")
                    break

                send_full_message(client_socket, response)

            except Exception as e:
                error_message = f"ERROR {str(e)}"
                try:
                    send_full_message(client_socket, error_message)
                except:
                    pass
                print(f"[SERVER] Eroare cu clientul {addr}: {e}")
                break


def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((HOST, PORT))
        server_socket.listen()

        print(f"[SERVER] Asculta pe {HOST}:{PORT}")

        while True:
            client_socket, addr = server_socket.accept()
            thread = threading.Thread(target=handle_client, args=(client_socket, addr))
            thread.daemon = True
            thread.start()


if __name__ == "__main__":
    start_server()
