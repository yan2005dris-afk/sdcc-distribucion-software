# Fase 1 — Comprender el problema (Allison Reyes)

## 1. Escenario empresarial
**Empresa:** *Distrisur Ltda.*, una PyME de distribución y ferretería con **20 computadores** repartidos en **3 sucursales** (bodegas y puntos de venta).  
Todos los equipos ejecutan una aplicación interna de inventario y facturación que recibe correcciones y mejoras cada 2 a 4 semanas.

Actualmente, cuando sale una nueva versión:
- Un técnico debe desplazarse con una memoria USB o conectarse por escritorio remoto equipo por equipo.
- Si se intenta descargar desde internet, las conexiones lentas o inestables provocan cortes frecuentes.
- Los empleados suelen cerrar la ventana de actualización o apagar el equipo a mitad del proceso, obligando a empezar la descarga desde cero.

## 2. Necesidades del cliente
1. Instalar y actualizar la aplicación en todos los equipos de forma **autónoma** (sin intervención técnica presencial).
2. **No depender permanentemente de internet** ni de tiendas de aplicaciones (Microsoft Store, Play Store, etc.).
3. **Tolerancia a interrupciones (estilo launcher de videojuegos):** si el usuario cierra el actualizador o se corta la red, al volver a abrirlo debe **reanudar desde donde quedó**, no reiniciar desde 0%.
4. Garantizar que una descarga incompleta o corrupta **nunca dañe la versión actual** que está funcionando.

## 3. Restricciones reales
- **Económicas:** Presupuesto muy limitado; se busca evitar licencias mensuales por dispositivo (MDM comercial) o planes cloud costosos.
- **Tecnológicas:** Equipos de oficina modestos (4–8 GB RAM, discos HDD/SSD pequeños), red local (LAN) funcional pero salida a internet lenta e intermitente.
- **Operativas:** No hay personal de TI en las sucursales; los usuarios finales no tienen permisos de administrador ni conocimientos técnicos.

## 4. Preguntas clave antes de elegir una solución
1. ¿Cuál es el tamaño promedio de cada actualización y con qué frecuencia se publica?
2. ¿Las sucursales cuentan con al menos un equipo encendido en la red local que pueda actuar como nodo/caché?
3. ¿Qué ocurre si una actualización llega corrupta o si la nueva versión falla al arrancar?
4. ¿Cómo se sincroniza la nueva versión hacia el servidor local cuando sí hay conectividad temporal (o mediante un paquete offline)?

## 5. Supuestos declarados
- Existe una red local (LAN) operativa dentro de cada sucursal.
- Al menos un equipo (o mini-PC / Raspberry Pi / servidor existente) puede servir archivos HTTP en la LAN.
- El paquete de actualización pesa entre 50 MB y 300 MB (suficiente para que un corte de red o cierre de app sea un problema real si no hay reanudación).
- No se requiere publicar la aplicación al público general, solo a los equipos internos de la empresa.
