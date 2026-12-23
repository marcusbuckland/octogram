"""A small local web page for the Octogram solver. Run it, then pick a puzzle and press Solve."""
import argparse
import contextlib
import io
import json
import multiprocessing
import random
import select
import signal
import socket
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from Octogram import Octogram

PAGE = Path(__file__).with_name('gui.html')
PUZZLES = {
    'octogram': Octogram.solve_octogram,
    'cross': Octogram.solve_cross,
    'rectangle': Octogram.solve_rectangle,
    'zig_zag': Octogram.solve_zig_zag,
}


def solve_puzzle(name):
    """Returns the solved board as a list of rows, or None if there is no solution."""
    octogram = Octogram()
    octogram.generate_pieces()
    random.shuffle(octogram.pieces)
    with contextlib.redirect_stdout(io.StringIO()):
        PUZZLES[name](octogram)
    board = octogram.board.tolist()
    return None if any(0 in row for row in board) else board


def solve_worker(name, connection):
    signal.signal(signal.SIGINT, signal.SIG_IGN)  # Ctrl+C is handled by the server
    connection.send(solve_puzzle(name))


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.respond(200, 'text/html; charset=utf-8', PAGE.read_bytes())
        else:
            self.send_error(404)

    def do_POST(self):
        name = self.path.removeprefix('/solve/')
        if name not in PUZZLES:
            self.send_error(404)
            return

        # Solve in a separate process, so it can be stopped part way through
        receiver, sender = multiprocessing.Pipe(duplex=False)
        process = multiprocessing.Process(target=solve_worker, args=(name, sender), daemon=True)
        process.start()
        sender.close()
        try:
            while not receiver.poll(0.1):
                if self.browser_has_gone():
                    return
            board = receiver.recv()
        except EOFError:
            self.send_error(500, 'The solver stopped unexpectedly')
            return
        finally:
            process.terminate()
            process.join()
            receiver.close()
        self.respond(200, 'application/json', json.dumps({'board': board}).encode())

    def browser_has_gone(self):
        """True once the page has pressed Stop, or been closed."""
        readable, _, _ = select.select([self.connection], [], [], 0)
        if not readable:
            return False
        try:
            return self.connection.recv(1, socket.MSG_PEEK) == b''
        except ConnectionError:
            return True

    def respond(self, status, content_type, body):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def main():
    parser = argparse.ArgumentParser(description='Opens the Octogram solver in your browser')
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--no-browser', action='store_true', help="don't open a browser window")
    args = parser.parse_args()

    try:
        server = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
    except OSError as error:
        parser.exit(1, f'Could not use port {args.port} ({error.strerror}). Try another with --port.\n')

    url = f'http://127.0.0.1:{server.server_port}'
    print(f'Octogram is running at {url} (press Ctrl+C to quit)', flush=True)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()


if __name__ == '__main__':
    main()
