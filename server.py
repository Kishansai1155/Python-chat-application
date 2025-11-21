import socket
import threading

host = "localhost"
port = 8888

clients = []
usernames = {}  # socket -> username


def broadcast(msg, sender=None):
    """Send message to all connected clients except sender."""
    for client in clients:
        if client != sender:
            try:
                client.send(msg.encode())
            except:
                # Remove broken socket
                client.close()
                if client in clients:
                    clients.remove(client)


def handle_client(conn, addr):
    print(f"Connected: {addr}")

    try:
        conn.send("UserName ?".encode())
        username = conn.recv(1024).decode()

        usernames[conn] = username
        broadcast(f"{username} joined the chat")

        while True:
            data = conn.recv(1024)
            if not data:
                break

            msg = data.decode()
            broadcast(f"{username}: {msg}", sender=conn)

    except Exception as e:
        print("Error:", e)

    finally:
        # Remove user when disconnected
        if conn in clients:
            clients.remove(conn)

        left_user = usernames.get(conn, "A user")
        broadcast(f"{left_user} left the chat")

        if conn in usernames:
            del usernames[conn]

        conn.close()


def start_server():
    print(f"Server running at {host}:{port}")

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((host, port))
    server.listen()

    while True:
        conn, addr = server.accept()
        clients.append(conn)

        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.start()


start_server()
