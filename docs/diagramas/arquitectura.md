# Diagramas de Arquitectura y Flujo — Temática 09

Estos diagramas ilustran la solución inicial (PoC), el mecanismo de descarga reanudable probado en la Fase 3 y la evolución recomendada para producción en la Fase 4.

---

## 1. Arquitectura de la PoC (Servidor Local LAN sin Internet)

```mermaid
flowchart LR
    subgraph LAN["Red Local de Sucursal (Sin acceso a Internet)"]
        S["Servidor Local HTTP\n(server.py)\n/manifest.json\n/packages/*.bin"]
        C1["Equipo 1\n(updater.py)"]
        C2["Equipo 2\n(updater.py)"]
        C3["Equipo N\n(updater.py)"]

        C1 -- "1. GET /manifest.json\n2. GET /packages/... (HTTP Range)" --> S
        C2 -- "Pull automático" --> S
        C3 -- "Pull automático" --> S
    end

    Internet(("Internet / Tiendas"))
    Internet -. "X Sin dependencia permanente" .- LAN
```

---

## 2. Flujo de Descarga Reanudable (HTTP 206) y Validación SHA-256

```mermaid
sequenceDiagram
    participant U as Agente Cliente (updater.py)
    participant D as Disco Local (.part / installed)
    participant S as Servidor Local LAN (server.py)

    U->>S: GET /manifest.json
    S-->>U: 200 OK (version: 1.2.0, sha256, size)
    U->>S: GET /packages/app-v1.2.0.bin
    S-->>U: 200 OK (stream de bytes)
    U->>D: Guarda progreso en app-v1.2.0.bin.part (~35%)

    Note over U,D: Corte de red o cierre abrupto (SIGTERM)

    Note over U: Usuario vuelve a abrir el actualizador
    U->>D: Lee tamaño de app-v1.2.0.bin.part (753664 bytes)
    U->>S: GET /packages/app-v1.2.0.bin<br/>Range: bytes=753664-
    S-->>U: 206 Partial Content (bytes restantes)
    U->>D: Completa archivo y calcula SHA-256

    alt SHA-256 coincide con manifest.json
        U->>D: Instala v1.2.0 y limpia .part
    else SHA-256 NO coincide (Paquete corrupto)
        U->>D: Elimina .part corrupto y mantiene versión anterior intacta
    end
```

---

## 3. Arquitectura Final Recomendada (Fase 4 — Modelo Híbrido para Producción)

```mermaid
flowchart TB
    Cloud["Repositorio Cloud Económico\n(Paquetes + manifest.json firmado con Ed25519)"]

    subgraph S1["Sucursal 1 (LAN)"]
        N1["Servidor Local / Caché"]
        PC1["Equipos (Agente con\nHTTP Range + Firma + Rollback)"]
        N1 <--> PC1
    end

    subgraph S2["Sucursal 2 (LAN)"]
        N2["Servidor Local / Caché"]
        PC2["Equipos (Agente con\nHTTP Range + Firma + Rollback)"]
        N2 <--> PC2
    end

    subgraph S3["Sucursal 3 (LAN)"]
        N3["Servidor Local / Caché"]
        PC3["Equipos (Agente con\nHTTP Range + Firma + Rollback)"]
        N3 <--> PC3
    end

    Cloud -- "Sincronización 1 sola vez\n(cuando hay internet / nocturna)" --> N1
    Cloud -- "Sincronización 1 sola vez" --> N2
    Cloud -- "Sincronización 1 sola vez" --> N3
```
