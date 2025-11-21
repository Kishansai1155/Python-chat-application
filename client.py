import socket
import threading
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

server_ip = "localhost"
server_port = 8888

class Client(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Chat Client")
        self.geometry("550x450")

        self.sock = None
        self.connected = False
        self.username = tk.StringVar()

        self.build_ui()

    def build_ui(self):
        top = ttk.Frame(self)
        top.pack(fill="x", padx=10, pady=10)

        ttk.Label(top, text="UserName").pack(side="left")
        ttk.Entry(top, textvariable=self.username, width=20).pack(side="left", padx=5)
        ttk.Button(top, text="Connect", command=self.connect_to_server).pack(side="left", padx=5)

        self.chat_box = scrolledtext.ScrolledText(self, state="disabled", wrap="word")
        self.chat_box.pack(fill="both", expand=True, padx=10, pady=10)

        bottom = ttk.Frame(self)
        bottom.pack(fill="x", padx=10, pady=10)

        self.msgvar = tk.StringVar()
        ttk.Entry(bottom, textvariable=self.msgvar, width=40).pack(side="left", padx=5)
        ttk.Button(bottom, text="Send", command=self.send_message).pack(side="left")

    def connect_to_server(self):
        if self.connected:
            return
        
        try:
            self.sock = socket.socket()
            self.sock.connect((server_ip, server_port))
            self.connected = True

            # Receive "UserName ?" from server
            prompt = self.sock.recv(1024).decode()
            print(prompt)

            # Send username to server
            self.sock.send(self.username.get().encode())

            # Start receiving messages
            threading.Thread(target=self.receive_message, daemon=True).start()

            self.add_to_chat("Connected to server...\n")

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def send_message(self):
        msg = self.msgvar.get()
        if msg and self.connected:
            self.sock.send(msg.encode())
            self.msgvar.set("")

    def receive_message(self):
        while True:
            try:
                msg = self.sock.recv(1024).decode()
                if not msg:
                    break
                self.add_to_chat(msg)
            except:
                break

    def add_to_chat(self, msg):
        self.chat_box.config(state="normal")
        self.chat_box.insert("end", msg + "\n")
        self.chat_box.config(state="disabled")
        self.chat_box.see("end")


c = Client()
c.mainloop()
