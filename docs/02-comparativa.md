# Fase 2 — Evaluar alternativas (Gino Bermúdez)

## 1. Alternativas propuestas

### Alternativa A — Distribución Cloud / Tiendas (GitHub Releases, S3/CDN o Microsoft Store)
- **Cómo funciona:** Los paquetes se suben a la nube o a una tienda oficial. Cada uno de los 20 equipos descarga directamente desde internet.
- **Ventajas:** Cero infraestructura local que mantener; muy rápida de poner en marcha inicialmente.
- **Desventajas:** Depende 100% de internet estable; multiplica el consumo de ancho de banda externo (20 equipos bajando lo mismo); las tiendas imponen revisiones, cuentas y políticas; una descarga estándar sin soporte de reanudación se pierde ante cortes.

### Alternativa B — Servidor Local en LAN + Agente Pull con descarga reanudable (HTTP Range) *(Decisión inicial)*
- **Cómo funciona:** Un servidor HTTP ligero en la red local (LAN) aloja los paquetes y un archivo `manifest.json` (versión + hash `SHA-256`). Cada equipo ejecuta un agente ligero (inspirado en launchers de videojuegos como Steam o Riot Client) que:
  1. Consulta el manifiesto en la LAN (sin necesitar internet).
  2. Descarga el paquete en un archivo temporal `.part` usando **HTTP Range (`206 Partial Content`)**.
  3. Si se cierra la app o cae la red, al volver **continúa desde el último byte descargado**.
  4. Verifica `SHA-256` antes de reemplazar la versión instalada.
- **Ventajas:** Funciona 100% sin internet en la sucursal; sin costos de licencias ni tiendas; reanuda descargas interrumpidas; transferencia a velocidad LAN.
- **Desventajas:** Requiere mantener un servidor/caché local; la versión inicial no incluye firma criptográfica avanzada ni panel centralizado de auditoría.

### Alternativa C — Gestión centralizada de flota (Ansible Pull / MDM open-source como Fleet o Headwind)
- **Cómo funciona:** Una plataforma MDM o de gestión de configuración administra el estado de todos los equipos, políticas y paquetes de forma centralizada.
- **Ventajas:** Máximo control, inventario de dispositivos, auditoría y despliegue remoto masivo.
- **Desventajas:** Alta complejidad de instalación y mantenimiento para una PyME sin equipo de TI dedicado; suele requerir conectividad con el servidor central y mayor consumo de recursos.

---

## 2. Matriz comparativa

| Criterio | A. Cloud / Tiendas | B. Servidor Local LAN + Agente Reanudable | C. MDM / Ansible |
| :--- | :---: | :---: | :---: |
| **Costo mensual** | Bajo–Medio (tráfico/cuotas) | **Muy bajo (hardware existente)** | Medio–Alto (operación/hosting) |
| **Funcionamiento sin internet** | No | **Sí (100% LAN)** | Parcial (requiere configuración extra) |
| **Reanudación tras cierre/corte** | Depende del cliente/navegador | **Sí (HTTP Range + `.part`)** | Parcial |
| **Dependencia de terceros** | Alta (tiendas/cloud) | **Muy baja** | Media |
| **Complejidad de mantenimiento** | Baja | **Baja–Media** | Alta |
| **Seguridad e integridad** | Alta (TLS/tiendas) | **Media (requiere SHA-256 + firma)** | Alta |
| **Crecimiento / Escalabilidad** | Alta (global) | **Media (requiere replicar a sucursales)** | Alta (flotas grandes) |

---

## 3. Decisión inicial y justificación
Se selecciona la **Alternativa B (Servidor Local en LAN + Agente Pull con descarga reanudable)** porque:
1. Ataca directamente las tres restricciones del escenario: **sin internet permanente**, **sin tiendas** y **sin intervención presencial**.
2. Aplica el principio de los launchers de videojuegos (**descarga reanudable por bytes con `HTTP Range`**) para que cerrar el actualizador o sufrir un microcorte no desperdicie progreso.
3. Tiene un costo cercano a cero y una complejidad asumible para una PyME.

> **Hipótesis a comprobar en la Fase 3:**  
> 1. Un equipo puede actualizarse automáticamente en una red sin internet.  
> 2. Si el proceso se interrumpe a mitad de la descarga, puede reanudar exactamente desde donde quedó sin corromper el paquete.  
> 3. Si el paquete llega corrupto, el agente lo detecta y no rompe la versión instalada.
