# Fase 3 — Experimentar y comprobar (Yandris Rivera)

## 1. Diseño de la Prueba de Concepto (PoC)
Para validar las hipótesis sin construir una aplicación completa, se implementó una PoC reproducible en [`poc/`](../poc/):
- **Servidor local (`poc/server/server.py`):** Servidor HTTP ligero en Python con soporte explícito de cabeceras `Range` (`HTTP 206 Partial Content`) y limitación opcional de velocidad para simular redes lentas. Sirve `/manifest.json` y `/packages/<archivo>`.
- **Agente cliente (`poc/client/updater.py`):**
  - Lee la versión instalada localmente (`installed/version.txt`).
  - Consulta `/manifest.json` en el servidor LAN.
  - Descarga el paquete en `downloads/<archivo>.part` enviando `Range: bytes=<tamaño_actual>-` si ya existe progreso previo.
  - Verifica el hash `SHA-256` del archivo completo antes de instalar.
  - Solo si el hash coincide, reemplaza la versión instalada.

## 2. Experimentos realizados

### Prueba 1 — Actualización automática en red local (sin internet)
- **Escenario:** El cliente tiene instalada `v1.0.0`. El servidor local publica `v1.1.0` (paquete de 2 MB). Todo ocurre en `localhost` / red local aislada sin salida a internet.
- **Resultado esperado:** El agente detecta `v1.1.0`, descarga el paquete completo, valida `SHA-256` y actualiza a `v1.1.0` sin intervención humana.
- **Evidencia:** [`evidencias/prueba1_normal.log`](../evidencias/prueba1_normal.log)

### Prueba 2 (Adversa) — Cierre abrupto a mitad de descarga y reanudación (estilo launcher de videojuegos)
- **Escenario:** El servidor publica `v1.2.0` con velocidad limitada (simulación de red saturada). Se inicia el agente y se **interrumpe abruptamente (`SIGTERM` / cierre de app)** cuando lleva aproximadamente el 35–50% descargado. Luego se vuelve a ejecutar el agente.
- **Resultado esperado:**
  1. En la primera ejecución queda guardado el archivo `.part` con los bytes descargados hasta el corte.
  2. En la segunda ejecución el cliente envía `Range: bytes=<offset>-`, el servidor responde `206 Partial Content`, continúa exactamente desde ese byte y completa la instalación con `SHA-256` válido.
- **Evidencia:** [`evidencias/prueba2_reanudacion.log`](../evidencias/prueba2_reanudacion.log)

### Prueba 3 (Adversa) — Paquete corrupto en el servidor
- **Escenario:** Se publica `v1.3.0`, pero el archivo binario en el servidor es alterado (corrupción en disco o transferencia) sin coincidir con el `SHA-256` declarado en `manifest.json`.
- **Resultado esperado:** El agente descarga el archivo, detecta la discrepancia de `SHA-256`, **aborta la instalación**, elimina el temporal corrupto y mantiene `v1.2.0` intacta y operativa.
- **Evidencia:** [`evidencias/prueba3_corrupto.log`](../evidencias/prueba3_corrupto.log)

## 3. Limitaciones identificadas durante la experimentación
1. **Sin rollback ante fallos en tiempo de ejecución:** Si un paquete tiene `SHA-256` válido pero la nueva versión contiene un bug que impide arrancar la app, el agente actual no revierte automáticamente a la versión anterior.
2. **Integridad sin autenticidad:** El `SHA-256` dentro de `manifest.json` protege contra corrupción accidental, pero no contra un atacante en la LAN que modifique tanto el paquete como el `manifest.json` (falta firma criptográfica asimétrica, ej. Ed25519).
3. **Descarga de paquete completo (sin deltas):** Aunque reanuda descargas, cada versión nueva sigue descargando el paquete entero en vez de solo los bloques modificados (como hacen Steam o `rsync`).
