"""Interior de Bubblewrap. Reenvía puertos de loopback a los sockets que Custodia publica en /relay.

18531 · inferencia local · /relay/local
18532 · proxy HTTP y CONNECT hacia destinos públicos · /relay/net
18533 · Context7 · /relay/context7
"""

import os
import select
import socket
import socketserver
import subprocess
import sys
import threading

ROUTES = {18531: "/relay/local", 18532: "/relay/net", 18533: "/relay/context7"}


class Server(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True


class Relay(socketserver.BaseRequestHandler):
    def handle(self):
        try:
            with socket.socket(socket.AF_UNIX) as upstream:
                upstream.connect(self.server.target)
                peers = [self.request, upstream]
                while True:
                    ready, _, _ = select.select(peers, [], [], 920)
                    if not ready:
                        return
                    for peer in ready:
                        buf = peer.recv(65536)
                        if not buf:
                            return
                        peers[1 - peers.index(peer)].sendall(buf)
        except OSError:
            # Un extremo cerró la conexión: no ensuciar el registro de la sesión.
            return


if __name__ == "__main__":
    for port, target in ROUTES.items():
        if os.path.exists(target):
            server = Server(("127.0.0.1", port), Relay)
            server.target = target
            threading.Thread(target=server.serve_forever, daemon=True).start()
    raise SystemExit(subprocess.call(sys.argv[1:]))
