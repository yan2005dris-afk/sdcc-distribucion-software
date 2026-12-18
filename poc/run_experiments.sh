#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
POC_DIR="$ROOT_DIR/poc"
EVID_DIR="$ROOT_DIR/evidencias"
WORK_DIR="$POC_DIR/.work"

rm -rf "$WORK_DIR"
mkdir -p "$WORK_DIR/server_data/packages" "$WORK_DIR/client_installed" "$WORK_DIR/client_downloads" "$EVID_DIR"

echo "1.0.0" > "$WORK_DIR/client_installed/version.txt"

publish_version() {
  local version="$1"
  local size_mb="$2"
  local pkg_name="app-v${version}.bin"
  local pkg_path="$WORK_DIR/server_data/packages/$pkg_name"

  dd if=/dev/urandom of="$pkg_path" bs=1M count="$size_mb" status=none
  local sha
  sha="$(sha256sum "$pkg_path" | awk '{print $1}')"
  local bytes
  bytes="$(stat -c%s "$pkg_path")"

  cat > "$WORK_DIR/server_data/manifest.json" <<EOF
{
  "version": "${version}",
  "file": "packages/${pkg_name}",
  "size": ${bytes},
  "sha256": "${sha}"
}
EOF
}

cleanup() {
  if [[ -n "${SERVER_PID:-}" ]] && kill -0 "$SERVER_PID" 2>/dev/null; then
    kill "$SERVER_PID" 2>/dev/null || true
    wait "$SERVER_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT

echo "=== PRUEBA 1: Actualizacion normal en red local (sin internet) ==="
publish_version "1.1.0" 2
python3 "$POC_DIR/server/server.py" --port 18081 --dir "$WORK_DIR/server_data" > "$WORK_DIR/server1.log" 2>&1 &
SERVER_PID=$!
sleep 0.5
python3 "$POC_DIR/client/updater.py" \
  --server http://127.0.0.1:18081 \
  --install-dir "$WORK_DIR/client_installed" \
  --download-dir "$WORK_DIR/client_downloads" | tee "$EVID_DIR/prueba1_normal.log"
kill "$SERVER_PID" && wait "$SERVER_PID" 2>/dev/null || true
unset SERVER_PID

echo ""
echo "=== PRUEBA 2 (Adversa): Cierre a mitad de descarga y reanudacion HTTP 206 ==="
publish_version "1.2.0" 2
python3 "$POC_DIR/server/server.py" --port 18082 --dir "$WORK_DIR/server_data" --throttle-kbps 512 > "$WORK_DIR/server2.log" 2>&1 &
SERVER_PID=$!
sleep 0.5

{
  echo "--- Ejecucion 1 (se interrumpe abruptamente a los 1.5s) ---"
  python3 "$POC_DIR/client/updater.py" \
    --server http://127.0.0.1:18082 \
    --install-dir "$WORK_DIR/client_installed" \
    --download-dir "$WORK_DIR/client_downloads" &
  CLIENT_PID=$!
  sleep 1.5
  echo "[TEST] Simulando cierre abrupto del actualizador (SIGTERM)..."
  kill -TERM "$CLIENT_PID" 2>/dev/null || true
  wait "$CLIENT_PID" 2>/dev/null || true
  echo "[TEST] Archivo .part conservado en disco:"
  ls -lh "$WORK_DIR/client_downloads/"

  echo ""
  echo "--- Ejecucion 2 (el usuario vuelve a abrir el actualizador y reanuda) ---"
  python3 "$POC_DIR/client/updater.py" \
    --server http://127.0.0.1:18082 \
    --install-dir "$WORK_DIR/client_installed" \
    --download-dir "$WORK_DIR/client_downloads"
} | tee "$EVID_DIR/prueba2_reanudacion.log"

kill "$SERVER_PID" && wait "$SERVER_PID" 2>/dev/null || true
unset SERVER_PID

echo ""
echo "=== PRUEBA 3 (Adversa): Paquete corrupto rechazado por SHA-256 ==="
publish_version "1.3.0" 1
# Corrompemos el archivo en el servidor despues de calcular su SHA-256 en manifest.json
printf "CORRUPTED_BYTES" | dd of="$WORK_DIR/server_data/packages/app-v1.3.0.bin" bs=1 seek=0 conv=notrunc status=none

python3 "$POC_DIR/server/server.py" --port 18083 --dir "$WORK_DIR/server_data" > "$WORK_DIR/server3.log" 2>&1 &
SERVER_PID=$!
sleep 0.5

set +e
python3 "$POC_DIR/client/updater.py" \
  --server http://127.0.0.1:18083 \
  --install-dir "$WORK_DIR/client_installed" \
  --download-dir "$WORK_DIR/client_downloads" | tee "$EVID_DIR/prueba3_corrupto.log"
EXIT_CODE=$?
set -e
echo "[TEST] Codigo de salida esperado (2 = rechazo por integridad): $EXIT_CODE" | tee -a "$EVID_DIR/prueba3_corrupto.log"

kill "$SERVER_PID" && wait "$SERVER_PID" 2>/dev/null || true
unset SERVER_PID

echo ""
echo "Experimentos completados. Evidencias guardadas en: $EVID_DIR"
