# Guion del video obligatorio (5 a 8 minutos — 4 integrantes)

**Duración objetivo:** 7 minutos y 15 segundos (dentro del rango obligatorio de 5 a 8 minutos).  
**Formato sugerido:** Pantalla compartida con diapositivas simples (o el propio repo en GitHub) + terminal en vivo para la Fase 3.

---

## Bloque 1 — Allison Reyes (0:00 – 1:30)
**Pregunta que responde:** *¿Qué problema intentamos resolver?*
- Presentar al grupo y la **Temática 09: Distribución y actualización de software**.
- Explicar el escenario (*Distrisur Ltda.*, 20 equipos en 3 sucursales, internet inestable, sin TI presencial, sin tiendas de aplicaciones).
- Destacar el problema cotidiano: los usuarios cierran el actualizador o se corta la red y hay que bajar todo de nuevo (como pasaba antes con los instaladores tradicionales frente a los launchers de videojuegos modernos).
- Mencionar las restricciones económicas, tecnológicas y operativas.

## Bloque 2 — Gino Bermúdez (1:30 – 3:15)
**Pregunta que responde:** *¿Qué alternativas consideramos y por qué? ¿Qué decisión tomamos inicialmente?*
- Mostrar la tabla comparativa de [`docs/02-comparativa.md`](02-comparativa.md):
  1. **Cloud / Tiendas:** fácil, pero depende de internet y repite descargas.
  2. **Servidor Local LAN + Agente Pull reanudable:** funciona offline, barato, reanuda descargas con `HTTP Range`.
  3. **MDM / Ansible:** potente, pero sobredimensionado para una PyME sin TI.
- Justificar por qué se eligió inicialmente la **Alternativa B** y enunciar las 3 hipótesis que se van a probar.

## Bloque 3 — Yandris Rivera (3:15 – 5:45)
**Pregunta que responde:** *¿Qué comprobamos mediante los experimentos?*
- Mostrar brevemente la arquitectura de la PoC (`server.py` + `updater.py`).
- Ejecutar `./poc/run_experiments.sh` (o mostrar las 3 corridas en terminal):
  1. **Prueba 1 (Normal):** Actualización automática en red local sin internet (`v1.0.0` → `v1.1.0`).
  2. **Prueba 2 (Adversa — Reanudación):** Interrupción a mitad de descarga (~40%), mostrar el archivo `.part`, relanzar y mostrar `HTTP 206 Partial Content` continuando desde el byte exacto hasta completar `v1.2.0`.
  3. **Prueba 3 (Adversa — Corrupción):** Alterar paquete `v1.3.0`, mostrar que el agente detecta el fallo de `SHA-256`, rechaza la instalación y conserva `v1.2.0` intacta.

## Bloque 4 — Andy Alejando (5:45 – 7:15)
**Pregunta que responde:** *¿Qué limitaciones encontramos? ¿Qué decisión tomaríamos finalmente?*
- Explicar las limitaciones reales encontradas tras experimentar:
  - Falta de **rollback automático** si una versión válida crashea al arrancar.
  - `SHA-256` valida integridad pero no autenticidad (falta **firma digital**).
  - Descarga del paquete completo en vez de deltas.
- Conclusión: **Mantenemos** el servidor local LAN + descargas reanudables, pero **modificamos** el diseño final a un **esquema híbrido** (el servidor local sincroniza desde la nube una sola vez cuando hay internet, y distribuye en LAN con firma digital y rollback automático).
- Cierre breve con la reflexión final.
