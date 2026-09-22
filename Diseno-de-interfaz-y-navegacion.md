# Diseño de interfaz y navegación

La experiencia está diseñada para requerir pocas acciones antes y durante la actividad física. La información prioritaria debe ser visible de inmediato y las acciones de emergencia deben ser inequívocas.

[Ver los prototipos de las pantallas (PDF)](assets/safe-motion-pantallas.pdf). Fueron preparados con Claude Design y sirven como referencia visual para la implementación.

## Flujo principal

`Autenticación` → `Inicio` → `Guardianes` → `Preparar recorrido` → `Recorrido activo` → `Finalizar recorrido`

Desde el inicio también se accede a:

- Mapa comunitario de zonas de riesgo.
- Reporte de una zona con fotografía.
- Historial de recorridos.
- Invitaciones recibidas cuando el usuario actúa como guardián.

La implementación agrega una barra inferior para `Inicio`, `Guardianes`, `Riesgos` e `Historial`. En Inicio hay accesos directos a los demás flujos para que la demostración completa no dependa de notificaciones o sensores reales.

## Pantallas y funciones

| Pantalla | Funciones principales |
| --- | --- |
| Autenticación | Ingreso, registro y recuperación de acceso. |
| Inicio | Resumen de seguridad y accesos principales. |
| Guardianes | Invitar contactos y consultar el estado de cada invitación. |
| Preparar recorrido | Elegir tipo de actividad, consultar riesgos y seleccionar guardianes. |
| Recorrido activo | Mostrar tiempo, distancia, GPS, estado de sensores y guardianes conectados. |
| Monitoreo del guardián | Mostrar ubicación, trazado y estado de la sesión. |
| Alerta de incidente | Presentar cuenta regresiva de 30 segundos y acción clara para cancelar. |
| Alerta recibida | Mostrar tipo de incidente, hora, última ubicación y acceso al mapa. |
| Mapa de riesgos | Consultar puntos reportados y su evidencia. |
| Reportar riesgo | Registrar categoría, descripción, ubicación y fotografía. |
| Historial | Consultar recorridos finalizados y su información básica. |

La pantalla Alerta recibida enlaza con Monitoreo del guardián usando el identificador de la sesión. El Historial combina recorridos de demostración con los que el usuario finaliza mientras la aplicación permanece abierta.

## Componentes de interfaz

- `NavigationBar` o `NavigationDrawer` para las secciones principales.
- `TopAppBar` para título, navegación y acciones contextuales.
- `Card` para recorridos, guardianes y reportes.
- `FloatingActionButton` para iniciar un recorrido o reportar un riesgo.
- `AlertDialog` para confirmaciones.
- Indicadores de progreso para la cuenta regresiva de una alerta.
- Mapas, marcadores y paneles inferiores para ubicación y zonas de riesgo.
- `Snackbar` para confirmaciones y errores no críticos.

## Criterios de diseño

- Acciones principales grandes y fáciles de usar durante una actividad.
- Alto contraste y lectura rápida en exteriores o de noche.
- Estado de GPS, sensores y guardianes siempre visible durante el recorrido.
- Confirmación explícita antes de terminar una sesión.
- La alerta debe poder cancelarse rápidamente, pero sin cierres accidentales.

## Mocks y navegación

La navegación básica permite validar el flujo completo del MVP. Mientras se integran autenticación y servicios de backend, los estados de usuario, guardianes, recorridos, ubicaciones y alertas pueden representarse con datos simulados.

Referencias de diseño:

- [Material Design 3 para Android](https://m3.material.io/components?platform=android)
- [Guía de apariencia y estilo de Android](https://developer.android.com/guide/topics/ui/look-and-feel?hl=es-419)
