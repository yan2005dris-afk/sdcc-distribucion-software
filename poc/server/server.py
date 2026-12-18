#!/usr/bin/env python3
"""Servidor HTTP local (LAN) con soporte para HTTP Range (206 Partial Content)."""

import argparse
import os
import re
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

CHUNK_SIZE = 32 * 1024  # 32 KB


class RangeRequestHandler(BaseHTTPRequestHandler):
    data_dir = "."
    throttle_kbps = 0  # 0 = sin limite

    def log_message(self, format, *args):
        print(f"[SERVER] {self.address_string()} - {format % args}", flush=True)

    def do_GET(self):
        rel_path = self.path.lstrip("/")
        if not rel_path or ".." in rel_path:
            self.send_error(400, "Ruta invalida")
            return

        file_path = os.path.join(self.data_dir, rel_path)
        if not os.path.isfile(file_path):
            self.send_error(404, "Archivo no encontrado")
            return

        file_size = os.path.getsize(file_path)
        range_header = self.headers.get("Range")

        start = 0
        end = file_size - 1
        status_code = 200

        if range_header:
            match = re.match(r"bytes=(\d+)-(\d*)", range_header)
            if not match:
                self.send_error(416, "Range invalido")
                return
            start = int(match.group(1))
            if match.group(2):
                end = int(match.group(2))
            if start >= file_size or end >= file_size or start > end:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{file_size}")
                self.end_headers()
                return
            status_code = 206

        content_length = end - start + 1
        self.send_response(status_code)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(content_length))
        if status_code == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
        self.end_headers()

        bytes_per_sec = self.throttle_kbps * 1024 if self.throttle_kbps > 0 else 0

        try:
            with open(file_path, "rb") as f:
                f.seek(start)
                remaining = content_length
                while remaining > 0:
                    chunk = f.read(min(CHUNK_SIZE, remaining))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    self.wfile.flush()
                    remaining -= len(chunk)
                    if bytes_per_sec > 0:
                        time.sleep(len(chunk) / bytes_per_sec)
        except (BrokenPipeError, ConnectionResetError):
            print("[SERVER] Conexion cerrada abruptamente por el cliente.", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Servidor local de actualizaciones con HTTP Range")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--dir", required=True, help="Directorio con manifest.json y packages/")
    parser.add_argument("--throttle-kbps", type=int, default=0, help="Limite de velocidad en KB/s")
    args = parser.parse_args()

    RangeRequestHandler.data_dir = os.path.abspath(args.dir)
    RangeRequestHandler.throttle_kbps = args.throttle_kbps

    server = HTTPServer((args.host, args.port), RangeRequestHandler)
    print(
        f"[SERVER] Escuchando en http://{args.host}:{args.port} "
        f"(dir={RangeRequestHandler.data_dir}, throttle={args.throttle_kbps} KB/s)",
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
