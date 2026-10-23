# Diseño de interfaz y navegación

La experiencia está diseñada para requerir pocas acciones antes y durante la actividad física. La información prioritaria debe ser visible de inmediato y las acciones de emergencia deben ser inequívocas.

[Ver los prototipos de las pantallas (PDF)](assets/safe-motion-pantallas.pdf). Fueron preparados con Claude Design y sirven como referencia visual para la implementación.

## Flujo principal

`Autenticación` → `Inicio` → `Guardianes` → `Preparar recorrido` → `Recorrido activo` → `Finalizar recorrido`

Desde Preparar recorrido se puede abrir `Planear ruta` para calcular el camino hasta un destino antes de salir.

Desde el inicio también se accede a:

- Mapa comunitario de zonas de riesgo.
- Reporte de una zona con fotografía.
- Historial de recorridos.
- Invitaciones recibidas cuando el usuario actúa como guardián.

La implementación agrega una barra inferior para `Inicio`, `Guardianes`, `Riesgos` e `Historial`. En Inicio hay accesos directos a los demás flujos; los de monitoreo y alerta recibida permiten mostrar el rol del guardián, que en esta versión mono-usuario funciona con datos de prueba.

## Pantallas y funciones

| Pantalla | Funciones principales |
| --- | --- |
| Autenticación | Ingreso, registro y recuperación de contraseña con Firebase Authentication. |
| Inicio | Resumen de seguridad y accesos principales. |
| Guardianes | Invitar contactos y consultar el estado de cada invitación. |
| Preparar recorrido | Elegir tipo de actividad, seleccionar guardianes y abrir la planeación de ruta. |
| Planear ruta | Tomar la ubicación actual como origen, tocar el destino en el mapa, elegir a pie o en bicicleta y ver el trazado con distancia y tiempo estimados (OSRM). |
| Recorrido activo | Mostrar tiempo, distancia, estado del acelerómetro y del giroscopio, y guardianes conectados. |
| Monitoreo del guardián | Mostrar ubicación, trazado y estado de la sesión. |
| Alerta de incidente | Se abre sola cuando los sensores detectan una caída o inactividad; presenta la cuenta regresiva de 30 segundos y una acción clara para cancelar. |
| Alerta recibida | Mostrar tipo de incidente, hora, última ubicación y acceso al mapa. |
| Mapa de riesgos | Mapa real de Bogotá (OpenStreetMap con MapTiler) con los puntos reportados, su evidencia y la ubicación actual del usuario. |
| Reportar riesgo | Registrar categoría, descripción, ubicación del GPS con su dirección y fotografía tomada con la cámara o elegida de la galería. |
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

## Datos reales y simulados

La navegación permite recorrer el flujo completo del MVP. Desde la Entrega 2 la autenticación, el mapa, la ubicación, la cámara, la galería, los sensores y las rutas funcionan con servicios y hardware reales. Como la app es mono-usuario, los guardianes, las invitaciones, el monitoreo, las alertas recibidas y los contactos siguen representándose con datos de prueba. El detalle está en [Implementación mono-usuario](Implementacion-mono-usuario).

Referencias de diseño:

- [Material Design 3 para Android](https://m3.material.io/components?platform=android)
- [Guía de apariencia y estilo de Android](https://developer.android.com/guide/topics/ui/look-and-feel?hl=es-419)
