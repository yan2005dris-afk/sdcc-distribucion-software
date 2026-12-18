# Fase 4 — Reconsiderar las decisiones (Andy Alejando)

## 1. Análisis de resultados
Los experimentos confirmaron que la **Alternativa B (Servidor Local LAN + Agente Pull reanudable)** cumple con las restricciones críticas del escenario:
- **Comprobado:** Funciona sin acceso a internet, sin tiendas de aplicaciones y sin intervención presencial (Prueba 1).
- **Comprobado:** La descarga reanudable con `HTTP 206 Partial Content` resuelve el problema real de cierres inesperados y cortes de red, evitando reiniciar descargas desde cero (Prueba 2).
- **Comprobado:** La verificación `SHA-256` evita que un archivo corrupto rompa la aplicación instalada (Prueba 3).

## 2. Qué decisiones mantenemos
- **Mantener la distribución local en LAN (modelo pull):** Evita costos cloud, elimina la dependencia de internet permanente y aprovecha la velocidad de la red interna.
- **Mantener descargas reanudables con `HTTP Range` y archivo `.part`:** Es una solución simple (estándar HTTP, sin dependencias pesadas) con un impacto enorme en la experiencia del usuario en entornos inestables.

## 3. Qué decisiones modificamos a partir de las pruebas
A raíz de las limitaciones detectadas en la Fase 3, para llevar esta solución a producción **modificaríamos** el diseño inicial en tres puntos:
1. **Agregar Rollback automático (A/B o backup previo):** Guardar la versión anterior en `installed_prev/` y ejecutar un *healthcheck* tras instalar; si la nueva versión falla al iniciar, restaurar automáticamente la anterior.
2. **Agregar firma digital al `manifest.json` (Ed25519 / GPG):** El agente debe verificar la firma con una clave pública embebida, no solo el `SHA-256`, para evitar suplantación en la LAN.
3. **Modelo híbrido para sincronizar sucursales:** Mantener la distribución local dentro de cada sucursal, pero usar un repositorio cloud económico (o sincronización nocturna programada) únicamente para que el **servidor local de cada sucursal** descargue la nueva versión una sola vez cuando haya internet, en lugar de que los 20 clientes salgan a internet.

## 4. Aspectos que aún requieren investigación
- **Actualizaciones diferenciales (binary diff / chunks):** Evaluar herramientas como `zsync`, `bsdiff` o distribución por bloques para reducir aún más el tamaño transferido.
- **Gestión de permisos en Windows/Linux:** Definir si el agente corre como servicio del sistema (Windows Service / `systemd`) para actualizar sin pedir credenciales de administrador al usuario.
- **Telemetría mínima offline:** Cómo reportar qué versión tiene instalada cada equipo cuando la sucursal recupere conectividad.
