import socket

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024


def receive_full_message(sock):
    try:
        data = sock.recv(BUFFER_SIZE)
        if not data:
            return None

        string_data = data.decode("utf-8")

        first_space = string_data.find(" ")
        if first_space == -1 or not string_data[:first_space].isdigit():
            return "ERROR invalid response format from server"

        message_length = int(string_data[:first_space])
        full_data = string_data[first_space + 1:]

        while len(full_data) < message_length:
            data = sock.recv(BUFFER_SIZE)
            if not data:
                return None
            full_data += data.decode("utf-8")

        return full_data[:message_length]

    except Exception as e:
        return f"ERROR {e}"


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        print("Connected to server.")
        print("Comenzi disponibile: ADD, GET, REMOVE, LIST, COUNT, CLEAR, UPDATE, POP, QUIT")

        while True:
            command = input("client> ").strip()

            if not command:
                print("ERROR comanda goala")
                continue

            s.sendall(command.encode("utf-8"))

            response = receive_full_message(s)
            print(f"Server response: {response}")

            if command.upper() == "QUIT":
                break


if __name__ == "__main__":
    main()
