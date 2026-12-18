# Ingeniería bajo restricciones reales — Temática 09: Distribución y actualización de software

> **Materia:** Sistemas Distribuidos y Cloud Computing (2026-2)  
> **Temática 09:** Distribución y actualización de software sin depender permanentemente de internet, tiendas de aplicaciones o intervención técnica presencial.

---

## División del trabajo (4 integrantes)

| Integrante | Rol / Fase asignada | Entregable en el repo | Tiempo en video (Total ~7 min) |
| :--- | :--- | :--- | :--- |
| **Integrante 1** *(Nombre)* | **Fase 1:** Escenario, problema, restricciones y supuestos | [`docs/01-escenario.md`](docs/01-escenario.md) | ~1:30 min |
| **Integrante 2** *(Nombre)* | **Fase 2:** Comparativa (Cloud vs. Local LAN vs. MDM/Ansible) y decisión inicial | [`docs/02-comparativa.md`](docs/02-comparativa.md) | ~1:45 min |
| **Integrante 3** *(Nombre)* | **Fase 3:** PoC, experimentos (offline, reanudación HTTP Range, corrupción) y evidencias | [`docs/03-experimentos.md`](docs/03-experimentos.md) y [`poc/`](poc/) | ~2:30 min |
| **Integrante 4** *(Nombre)* | **Fase 4:** Limitaciones encontradas, reconsideración y decisión final | [`docs/04-decision-final.md`](docs/04-decision-final.md) | ~1:30 min |

Ver guion detallado del video en [`docs/guion-video-4-integrantes.md`](docs/guion-video-4-integrantes.md).

---

## Estructura del repositorio

```text
sdcc-distribucion-software/
├── README.md                          # Resumen general y plantilla lista para el foro
├── docs/
│   ├── 01-escenario.md                # Fase 1: Escenario, necesidades, restricciones y supuestos
│   ├── 02-comparativa.md              # Fase 2: Comparativa de 3 alternativas y decisión inicial
│   ├── 03-experimentos.md             # Fase 3: Diseño de experimentos, resultados y limitaciones
│   ├── 04-decision-final.md           # Fase 4: Reconsideración y decisión final
│   └── guion-video-4-integrantes.md   # Guion cronometrado (5–8 min) para los 4 integrantes
├── poc/
│   ├── server/                        # Servidor local LAN con soporte HTTP Range (206 Partial Content)
│   ├── client/                        # Agente updater con descarga reanudable (.part) y SHA-256
│   └── run_experiments.sh             # Script reproducible de las 3 pruebas
└── evidencias/                        # Logs generados por los experimentos
```

---

## Plantilla lista para publicar en el foro

**Asunto:** Grupo XX — Distribución y actualización de software

**Integrantes:**
- Integrante 1 — *(Nombre y apellido)*
- Integrante 2 — *(Nombre y apellido)*
- Integrante 3 — *(Nombre y apellido)*
- Integrante 4 — *(Nombre y apellido)*

### 1. Escenario empresarial
Una PyME de distribución con 20 equipos repartidos en 3 sucursales utiliza una aplicación interna de inventario y facturación. Las sucursales tienen conexiones a internet inestables o restringidas, no cuentan con personal de TI presencial y los usuarios suelen cerrar el equipo o la aplicación de actualización antes de que termine. Se requiere distribuir e instalar actualizaciones sin depender de tiendas de aplicaciones, visitas con USB ni internet permanente. *(Detalle completo en `docs/01-escenario.md`)*.

### 2. Alternativas consideradas
Se compararon 3 enfoques:
1. **Distribución Cloud / Tiendas (GitHub Releases / CDN + descarga estándar):** Simple al inicio, pero depende de internet constante, consume ancho de banda repetido por cada equipo y reinicia descargas ante cortes.
2. **Servidor Local en LAN + Agente Pull con descarga reanudable (HTTP Range, estilo launcher de videojuegos) *(Decisión inicial)*:** Un servidor ligero en la red local distribuye paquetes y un `manifest.json` con hash `SHA-256`. Los clientes descargan por bloques en un archivo `.part`, reanudan desde el último byte descargado si se cierra la app o cae la red, y verifican integridad antes de instalar.
3. **Gestión centralizada de flota (Ansible / MDM):** Alto control y auditoría, pero mayor complejidad operativa y curva de aprendizaje para una PyME sin equipo de TI dedicado.

*(Matriz completa en `docs/02-comparativa.md`)*.

### 3. Experimentación
Se construyó una PoC reproducible con un servidor HTTP local (soporte `Range` / `206 Partial Content`) y un agente cliente en Python:
- **Prueba 1 (Normal — Red local sin internet):** Actualización automática de `v1.0` a `v1.1` en red aislada sin acceso a internet, validando `SHA-256`.
- **Prueba 2 (Adversa — Cierre/interrupción a mitad de descarga):** Se interrumpió el cliente al ~40% de la descarga; al relanzarlo, continuó exactamente desde el byte guardado (`HTTP 206`) sin perder progreso.
- **Prueba 3 (Adversa — Paquete corrupto en servidor):** Se alteró el paquete publicado; el agente detectó la discrepancia de `SHA-256`, rechazó la actualización y mantuvo `v1.0` operativa.

*(Resultados, logs y limitaciones en `docs/03-experimentos.md` y `evidencias/`)*.

### 4. Decisión final
Se **mantiene** la arquitectura de servidor local LAN + agente pull con descargas reanudables, porque resolvió el funcionamiento sin internet y la tolerancia a cierres/cortes. Sin embargo, las pruebas evidenciaron limitaciones que llevan a **modificar** el diseño para producción: incorporar **rollback automático** si una versión nueva falla al arrancar, **firma criptográfica** del manifiesto (no solo `SHA-256`) y un mecanismo de **sincronización diferencial (deltas)** para reducir tráfico entre sucursales. *(Detalle en `docs/04-decision-final.md`)*.

### 5. Video explicativo y demostrativo
- *(Pegar aquí el enlace al video de 5–8 minutos)*

### 6. Recursos y evidencias
- *(Pegar aquí el enlace a este repositorio en GitHub)*
