# Implementación de UI

Esta página reúne las decisiones y el estado real de la interfaz de Safe Motion en Android Studio para la Entrega 1 (Diseño).
> Esta página describe la Entrega 1, en la que los servicios estaban simulados. Lo que se implementó de forma real en la Entrega 2 (autenticación, cámara, galería, almacenamiento interno, sensores, mapa, ubicación y rutas) está en [Implementación mono-usuario](Implementacion-mono-usuario).
## Alcance de esta entrega

- Interfaz completa en Jetpack Compose con navegación básica que cubre todos los casos de uso (ver [Casos de uso e historias de usuario](Casos-de-uso-e-historias-de-usuario)).
- Autenticación y servicios de backend simulados con datos mock.
- [Prototipos de las pantallas en PDF](assets/safe-motion-pantallas.pdf), preparados con Claude Design. El flujo está descrito en [Diseño de interfaz y navegación](Diseno-de-interfaz-y-navegacion).

## Arquitectura

| Elemento | Decisión |
| --- | --- |
| UI | Jetpack Compose con componentes de Material 3 |
| Actividades | Una sola `MainActivity`; las pantallas son composables |
| Navegación | Navigation 3: cada destino es un objeto `NavKey` serializable y `NavDisplay` muestra el destino activo |
| Estado | Un ViewModel por pantalla con `MutableStateFlow` privado y `StateFlow` de solo lectura; el estado baja a la UI y los eventos suben al ViewModel |
| Datos | Repositorios mock que entregan datos simulados a los ViewModel |
| Imágenes de red | Coil (`AsyncImage`) |
| Corrutinas | `viewModelScope` en los ViewModel; `LaunchedEffect` en la UI para efectos ligados a la pantalla |

## Estructura del proyecto

```
/ui
  /theme
  /components
  /screens
/data
/navigation
/utils
```

`MainActivity` solo llama a la función de navegación dentro de `setContent`.

## Convenciones del proyecto

- Ningún texto visible queda escrito en el código: todo está en `res/values/strings.xml` y se lee con `stringResource`.
- Los tamaños de texto usan `sp` y el resto de dimensiones usan `dp`.
- Todo composable propio recibe `modifier: Modifier = Modifier` y lo aplica en su contenedor raíz.
- Las pantallas no contienen lógica de negocio: reciben el estado y notifican eventos mediante callbacks.
- El `innerPadding` del `Scaffold` siempre se aplica al contenido.

## Pantallas por caso de uso

Los nombres de composables y ViewModel coinciden con el código publicado.

| Historia | Pantalla | Composable | ViewModel |
| --- | --- | --- | --- |
| HU-01 | Autenticación | `AuthScreen` | `AuthViewModel` |
| HU-02 | Guardianes | `GuardiansScreen` | `GuardiansViewModel` |
| HU-02 | Invitar guardianes | `SelectContactsScreen` | `GuardiansViewModel` |
| HU-03 | Invitaciones recibidas | `InvitationsScreen` | `InvitationsViewModel` |
| HU-04 | Preparar recorrido | `PrepareRunScreen` | `RunViewModel` |
| HU-04, HU-06, HU-07 | Recorrido activo | `ActiveRunScreen` | `RunViewModel` |
| HU-06, HU-07 | Alerta de incidente | `IncidentAlertScreen` | `RunViewModel` |
| HU-05 | Monitoreo del guardián | `MonitoringScreen` | `MonitoringViewModel` |
| HU-08 | Alerta recibida | `ReceivedAlertScreen` | `ReceivedAlertViewModel` |
| HU-09 | Mapa de riesgos | `RiskMapScreen` | `RiskMapViewModel` |
| HU-10 | Reportar riesgo | `ReportRiskScreen` | `ReportRiskViewModel` |
| HU-11 | Historial | `HistoryScreen` | `HistoryViewModel` |
| Todas | Inicio | `HomeScreen` | `HomeViewModel` |

## Flujo de navegación

La navegación se organiza con una barra inferior (Inicio, Guardianes, Riesgos, Historial). Desde Inicio también se accede a Invitaciones recibidas, Sesión que acompaño (monitoreo del guardián) y Alerta recibida.

```mermaid
flowchart TD
    A[Autenticación] --> I[Inicio]
    I --> G[Guardianes e invitaciones]
    I --> R[Preparar y realizar recorrido]
    I --> M[Monitoreo del guardián]
    I --> X[Alerta recibida]
    I --> Z[Mapa y reporte de riesgos]
    I --> H[Historial]
    X --> M
    R --> H
```

La barra inferior conecta Inicio, Guardianes, Riesgos e Historial. Los accesos de Inicio permiten demostrar todos los módulos; la alerta recibida abre la sesión correspondiente en Monitoreo del guardián.

## Qué está simulado

| Funcionalidad | Solución prevista | En la Entrega 1 | En la Entrega 2 |
| --- | --- | --- | --- |
| Autenticación | Firebase Auth | Repositorio mock con usuarios de prueba | Real: Firebase Authentication |
| Ubicación en vivo del corredor | GPS y Firestore | Coordenadas y trazado simulados | Ubicación actual real con FusedLocationProvider en el mapa de riesgos |
| Detección de caídas | Acelerómetro y giroscopio | Disparo simulado del flujo de alerta | Real: acelerómetro y giroscopio |
| Notificaciones a guardianes | Notificaciones push (FCM) | Pantalla de alerta recibida con datos de prueba | Sigue simulado |
| Mapa de riesgos | Servicio de mapas | Imagen vectorial (`map_background`), con variante para tema oscuro. Sin GPS ni mapa real. | Real: OpenStreetMap (osmdroid) con MapTiler |
| Evidencia fotográfica | Cámara y almacenamiento en la nube | Recuadro simulado (`EvidencePlaceholder`); "Tomar foto" y "Galería" solo marcan que hay una foto, no hay cámara real. | Real: cámara, galería y almacenamiento interno |
| Contactos | Agenda del teléfono | Lista de contactos de prueba | Sigue simulado |

El botón de llamada de Monitoreo y Alerta recibida abre el marcador telefónico del dispositivo mediante `ACTION_DIAL`; la llamada no se inicia automáticamente.

## Permisos previstos

Estos permisos se declararán y solicitarán en las entregas donde se implementen las funciones reales.

| Permiso | Pantalla donde se necesita |
| --- | --- |
| Ubicación (`ACCESS_FINE_LOCATION`) | Recorrido activo |
| Cámara | Reportar riesgo |
| Contactos (`READ_CONTACTS`) | Guardianes |
| Notificaciones (`POST_NOTIFICATIONS`) | Alerta recibida |

## Cómo ejecutar el proyecto

1. Clonar el repositorio: `git clone https://github.com/PUJ-ICM-1131/SafeMotion.git`
2. Abrirlo en Android Studio y esperar la sincronización de Gradle.
3. Ejecutar la configuración `app` en un emulador o en un dispositivo con Android 7.0 (API 24) o superior.

Versiones utilizadas en la Entrega 1:

| Componente | Versión |
| --- | --- |
| Android Gradle Plugin | 9.1.1 |
| Kotlin | 2.4.0 |
| Gradle | 9.3.1 |
| Compose BOM | 2026.08.00 |
| Navigation 3 | 1.0.1 |

## Capturas de la aplicación

Capturas tomadas en el emulador (Pixel 9), tema claro, agrupadas por flujo.

### Mapa y reporte de riesgos

<table>
<tr>
<td><img src="assets/mapa-riesgos.png" width="200"/><br><sub>Marcadores por categoría y leyenda con el conteo de cada una.</sub></td>
<td><img src="assets/mapa-detalle-zona.png" width="200"/><br><sub>Panel de detalle al tocar un marcador, con la evidencia y el botón para confirmar.</sub></td>
<td><img src="assets/reporte-vacio.png" width="200"/><br><sub>El botón Enviar reporte está deshabilitado hasta completar el formulario.</sub></td>
</tr>
<tr>
<td><img src="assets/reporte-error-foto.png" width="200"/><br><sub>Categoría, descripción y ubicación completas, pero sin foto: aparece el aviso de error.</sub></td>
<td><img src="assets/reporte-completo.png" width="200"/><br><sub>Con la foto agregada, el botón se habilita.</sub></td>
<td><img src="assets/reporte-enviado.png" width="200"/><br><sub>Mensaje de confirmación tras enviar el reporte.</sub></td>
</tr>
</table>

### Guardianes e invitaciones

<table>
<tr>
<td><img src="assets/guardianes-lista.png" width="200"/><br><sub>Guardianes con sus estados: aceptada, pendiente y rechazada.</sub></td>
<td><img src="assets/guardianes-seleccionar-contactos.png" width="200"/><br><sub>Selección de contactos con buscador, desde el botón Invitar.</sub></td>
<td><img src="assets/invitaciones-pendientes.png" width="200"/><br><sub>Invitaciones recibidas con las acciones Aceptar y Rechazar.</sub></td>
</tr>
<tr>
<td><img src="assets/invitaciones-confirmacion.png" width="200"/><br><sub>Mensaje de confirmación después de aceptar o rechazar.</sub></td>
<td><img src="assets/invitaciones-vacio.png" width="200"/><br><sub>Estado vacío cuando no hay invitaciones por responder.</sub></td>
<td></td>
</tr>
</table>

### Preparar y realizar el recorrido

<table>
<tr>
<td><img src="assets/preparar-recorrido.png" width="200"/><br><sub>Selección de tipo de actividad y guardianes de la salida. El GPS y los sensores se simulan en esta entrega.</sub></td>
<td><img src="assets/preparar-recorrido-error.png" width="200"/><br><sub>El recorrido no inicia si no se elige al menos un guardián.</sub></td>
<td><img src="assets/recorrido-activo.png" width="200"/><br><sub>Tiempo y distancia del recorrido en curso.</sub></td>
</tr>
<tr>
<td><img src="assets/alerta-cuenta-regresiva.png" width="200"/><br><sub>Ventana de 30 segundos para cancelar una alerta de caída.</sub></td>
<td><img src="assets/alerta-enviada.png" width="200"/><br><sub>Confirmación de que la alerta llegó a los guardianes.</sub></td>
<td><img src="assets/finalizar-recorrido-confirmacion.png" width="200"/><br><sub>Diálogo de confirmación antes de finalizar la sesión.</sub></td>
</tr>
<tr>
<td><img src="assets/recorrido-resumen.png" width="200"/><br><sub>Resumen final al terminar el recorrido.</sub></td>
<td></td>
<td></td>
</tr>
</table>

### Monitoreo, alerta recibida e historial

<table>
<tr>
<td><img src="assets/monitoreo-guardian.png" width="200"/><br><sub>Ubicación y estado de la sesión que se acompaña como guardián.</sub></td>
<td><img src="assets/alerta-recibida.png" width="200"/><br><sub>Detalle de la alerta recibida: tipo de incidente, hora y última ubicación.</sub></td>
<td><img src="assets/historial-lista.png" width="200"/><br><sub>Historial de recorridos finalizados.</sub></td>
</tr>
</table>


## Distribución del trabajo

| Integrante              | Responsabilidad |
| ------------------------ | ---------------- |
| Sebastián Peralta        | Preparar, iniciar y finalizar recorrido (HU-04); incidente simulado y cancelación con cuenta regresiva de 30 segundos (HU-06 y HU-07). |
| Samuel Giraldo           | Monitoreo del guardián (HU-05), alerta recibida (HU-08) e historial (HU-11). Integración de la navegación de todos los módulos. |
| Juan Diego Ariza         | Guardianes e invitaciones: enviar, aceptar y rechazar (HU-02 y HU-03). |
| Diego Alejandro Mendoza  | Mapa y reporte de riesgos (HU-09 y HU-10), incluida la validación de fotografía obligatoria con datos simulados. |
