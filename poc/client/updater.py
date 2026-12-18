#!/usr/bin/env python3
"""Agente cliente de actualizaciones con descarga reanudable (HTTP Range) y verificacion SHA-256."""

import argparse
import hashlib
import json
import os
import shutil
import sys
import urllib.error
import urllib.request

CHUNK_SIZE = 32 * 1024  # 32 KB


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def read_installed_version(install_dir: str) -> str:
    vfile = os.path.join(install_dir, "version.txt")
    if not os.path.exists(vfile):
        return "0.0.0"
    with open(vfile, "r", encoding="utf-8") as f:
        return f.read().strip()


def fetch_manifest(server_url: str) -> dict:
    url = f"{server_url.rstrip('/')}/manifest.json"
    print(f"[CLIENT] Consultando manifiesto en {url}", flush=True)
    with urllib.request.urlopen(url, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_resumable(server_url: str, remote_path: str, part_path: str, expected_size: int):
    existing_size = os.path.getsize(part_path) if os.path.exists(part_path) else 0
    if existing_size == expected_size:
        print(f"[CLIENT] Archivo .part ya completo ({existing_size}/{expected_size} bytes).", flush=True)
        return

    url = f"{server_url.rstrip('/')}/{remote_path.lstrip('/')}"
    headers = {}
    mode = "wb"
    if existing_size > 0:
        pct = (existing_size / expected_size) * 100
        print(
            f"[CLIENT] Progreso previo detectado: {existing_size}/{expected_size} bytes ({pct:.1f}%). "
            f"Enviando Range: bytes={existing_size}-",
            flush=True,
        )
        headers["Range"] = f"bytes={existing_size}-"
        mode = "ab"
    else:
        print(f"[CLIENT] Iniciando descarga nueva desde {url} ({expected_size} bytes)", flush=True)

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        status = resp.status
        print(f"[CLIENT] Respuesta del servidor: HTTP {status}", flush=True)
        if existing_size > 0 and status != 206:
            print("[CLIENT] El servidor no devolvio 206; reiniciando descarga desde 0.", flush=True)
            existing_size = 0
            mode = "wb"

        downloaded = existing_size
        last_printed_pct = -10
        with open(part_path, mode) as f:
            while True:
                chunk = resp.read(CHUNK_SIZE)
                if not chunk:
                    break
                f.write(chunk)
                f.flush()
                downloaded += len(chunk)
                pct = int((downloaded / expected_size) * 100)
                if pct >= last_printed_pct + 20 or downloaded == expected_size:
                    print(f"[CLIENT] Progreso: {downloaded}/{expected_size} bytes ({pct}%)", flush=True)
                    last_printed_pct = pct


def main():
    parser = argparse.ArgumentParser(description="Agente updater con reanudacion y SHA-256")
    parser.add_argument("--server", default="http://127.0.0.1:8080")
    parser.add_argument("--install-dir", required=True)
    parser.add_argument("--download-dir", required=True)
    args = parser.parse_args()

    os.makedirs(args.install_dir, exist_ok=True)
    os.makedirs(args.download_dir, exist_ok=True)

    current_version = read_installed_version(args.install_dir)
    print(f"[CLIENT] Version instalada actualmente: {current_version}", flush=True)

    manifest = fetch_manifest(args.server)
    target_version = manifest["version"]
    remote_path = manifest["file"]
    expected_sha256 = manifest["sha256"]
    expected_size = manifest["size"]

    if current_version == target_version:
        print(f"[CLIENT] Ya esta actualizada en la version {current_version}.", flush=True)
        return 0

    print(f"[CLIENT] Nueva version disponible: {target_version} (actual: {current_version})", flush=True)
    part_path = os.path.join(args.download_dir, os.path.basename(remote_path) + ".part")

    download_resumable(args.server, remote_path, part_path, expected_size)

    print("[CLIENT] Verificando integridad SHA-256...", flush=True)
    actual_sha256 = sha256_file(part_path)
    if actual_sha256 != expected_sha256:
        print(
            f"[CLIENT] ERROR DE INTEGRIDAD: esperado={expected_sha256[:16]}... "
            f"obtenido={actual_sha256[:16]}...",
            flush=True,
        )
        print("[CLIENT] Abortando instalacion y eliminando paquete corrupto.", flush=True)
        os.remove(part_path)
        print(f"[CLIENT] Version instalada permanece intacta: {read_installed_version(args.install_dir)}", flush=True)
        return 2

    print(f"[CLIENT] SHA-256 valido ({actual_sha256[:16]}...). Aplicando actualizacion...", flush=True)
    dest_bin = os.path.join(args.install_dir, "app.bin")
    shutil.move(part_path, dest_bin)
    with open(os.path.join(args.install_dir, "version.txt"), "w", encoding="utf-8") as f:
        f.write(target_version + "\n")

    print(f"[CLIENT] Actualizacion completada exitosamente a v{target_version}.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
