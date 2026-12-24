"""Cancellation for one local rendering request."""
import socket
import threading

class Cancelled(Exception):
    pass


class Control(threading.Event):
    """A job owns its sockets. Detached DNS/HTTP work may never publish results."""
    def __init__(self):
        super().__init__()
        self.lock = threading.Lock()
        self.sockets = set()
        self.finished = threading.Event()

    def check(self):
        if self.is_set():
            raise Cancelled

    def track(self, sock):
        with self.lock:
            self.check()
            self.sockets.add(sock)

    def forget(self, sock):
        with self.lock:
            self.sockets.discard(sock)

    def interrupt(self):
        with self.lock:
            for sock in self.sockets:
                try:
                    sock.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

    def cancel(self):
        self.set()
        self.interrupt()

    def run(self, fn):
        self.check()
        result = fn()
        self.check()
        return result
