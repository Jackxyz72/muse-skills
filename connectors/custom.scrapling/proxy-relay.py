#!/usr/bin/env python3
"""Local no-auth CONNECT relay -> authenticated egress proxy (env HTTPS_PROXY).
Chromium in this VM fails authenticated proxy CONNECTs; curl/raw sockets work.
This relay lets browsers use the egress proxy via plain localhost CONNECT.
"""
import base64, os, socket, threading
from urllib.parse import urlparse

u = urlparse(os.environ["HTTPS_PROXY"])
UP_HOST = socket.gethostbyname(u.hostname)
UP_PORT = u.port
AUTH = base64.b64encode(f"{u.username}:{u.password}".encode()).decode()
LISTEN = ("127.0.0.1", 18080)

def pipe(a, b):
    try:
        while True:
            data = a.recv(65536)
            if not data:
                break
            b.sendall(data)
    except OSError:
        pass
    finally:
        for s in (a, b):
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

def handle(client):
    try:
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = client.recv(4096)
            if not chunk:
                client.close(); return
            buf += chunk
        head, _, rest = buf.partition(b"\r\n\r\n")
        lines = head.decode(errors="replace").split("\r\n")
        method, target = lines[0].split(" ")[0], lines[0].split(" ")[1]
        up = socket.create_connection((UP_HOST, UP_PORT), timeout=30)
        if method.upper() == "CONNECT":
            req = (f"CONNECT {target} HTTP/1.1\r\nHost: {target}\r\n"
                   f"Proxy-Authorization: Basic {AUTH}\r\nProxy-Connection: keep-alive\r\n\r\n")
            up.sendall(req.encode())
            rbuf = b""
            while b"\r\n\r\n" not in rbuf:
                chunk = up.recv(4096)
                if not chunk:
                    client.close(); up.close(); return
                rbuf += chunk
            status = rbuf.split(b"\r\n")[0]
            client.sendall(status + b"\r\n\r\n")
            if b" 200 " not in status:
                client.close(); up.close(); return
            if rest:
                up.sendall(rest)
        else:
            # plain HTTP: forward request line + headers + auth
            new_head = lines[0] + f"\r\nProxy-Authorization: Basic {AUTH}"
            for ln in lines[1:]:
                new_head += "\r\n" + ln
            up.sendall((new_head + "\r\n\r\n").encode() + rest)
        t = threading.Thread(target=pipe, args=(up, client), daemon=True)
        t.start()
        pipe(client, up)
    except OSError:
        try: client.close()
        except OSError: pass

srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(LISTEN)
srv.listen(50)
print(f"relay listening on {LISTEN[0]}:{LISTEN[1]}", flush=True)
while True:
    c, _ = srv.accept()
    threading.Thread(target=handle, args=(c,), daemon=True).start()
