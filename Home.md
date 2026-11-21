# Safe Motion

![Corredor y ciclista usando Safe Motion](assets/portada-safe-motion.png)

**Seguridad activa para quienes corren o pedalean solos.**

Safe Motion es una aplicación móvil nativa para Android que acompaña a corredores y ciclistas durante entrenamientos en solitario. La solución combina seguimiento en tiempo real, guardianes de confianza, detección automática de incidentes y un mapa comunitario de zonas de riesgo.

## Equipo

**Equipo 2 - Nexo Móvil**

- Juan Diego Ariza
- Diego Alejandro Mendoza
- Samuel Giraldo
- Sebastián Peralta

## Problema

Muchas personas entrenan solas de madrugada o de noche. Ante una caída, un malestar o un evento de inseguridad, el protocolo habitual consiste en avisar manualmente antes y después de salir. Ese mecanismo falla precisamente cuando el usuario pierde la capacidad de reaccionar.

## Propuesta de valor

Safe Motion convierte la seguridad en el centro del producto:

- Acompañamiento por guardianes con ubicación en vivo.
- Detección de caídas o inactividad mediante acelerómetro y giroscopio.
- Ventana de 30 segundos para cancelar una falsa alarma.
- Alerta automática con una ubicación útil cuando el incidente se confirma.
- Consulta y reporte comunitario de zonas de riesgo con evidencia fotográfica.

## Contenido de la wiki

- [Propuesta y MVP](Propuesta-y-MVP)
- [Casos de uso e historias de usuario](Casos-de-uso-e-historias-de-usuario)
- [Modelo de clases](Modelo-de-clases)
- [Diseño de interfaz y navegación](Diseno-de-interfaz-y-navegacion)
- [Implementación de UI](Implementacion-de-UI) (Entrega 1)
- [Implementación mono-usuario](Implementacion-mono-usuario) (Entrega 2)
- [Implementación multiusuario](Implementacion-multiusuario) (Entrega 3)
- [Anexos](Anexos)

## Estado documentado

| Entrega | Contenido | Dónde está |
| --- | --- | --- |
| Entrega 1: Diseño | Propuesta, casos de uso, modelo de clases, prototipos e interfaz en Compose con datos simulados | [Implementación de UI](Implementacion-de-UI) |
| Entrega 2: Implementación mono-usuario | Autenticación con Firebase, cámara, galería y almacenamiento interno, sensores, mapa de OpenStreetMap con ubicación real y rutas entre dos puntos | [Implementación mono-usuario](Implementacion-mono-usuario) |
| Entrega 3: Implementación multiusuario | Firestore con varias cuentas, invitaciones, seguimiento en tiempo real del corredor y del guardián, notificaciones y contactos | [Implementación multiusuario](Implementacion-multiusuario) |

Los diagramas de casos de uso y de clases se actualizan en cada entrega. Las versiones anteriores se conservan en sus páginas para mostrar la evolución del diseño.

