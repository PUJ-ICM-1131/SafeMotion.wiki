# Implementación de UI

Esta página reúne las decisiones para construir la interfaz de Safe Motion en Android Studio para la Entrega 1 (Diseño). Los apartados pendientes se completarán conforme avance el código.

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

Los nombres de composables y ViewModel deben coincidir con el código: `[ajustar al código real]`.

| Historia | Pantalla | Composable | ViewModel |
| --- | --- | --- | --- |
| HU-01 | Autenticación | `AuthScreen` | `AuthViewModel` |
| HU-02 | Guardianes | `GuardiansScreen` | `GuardiansViewModel` |
| HU-02 | Invitar guardianes | `SelectContactsScreen` | `GuardiansViewModel` |
| HU-03 | Invitaciones recibidas | `InvitationsScreen` | `InvitationsViewModel` |
| HU-04 | Preparar recorrido | `PrepareRunScreen` | `RunViewModel` |
| HU-04, HU-06, HU-07 | Recorrido activo | `ActiveRunScreen` | `RunViewModel` |
| HU-06, HU-07 | Alerta de incidente | `IncidentAlertScreen` | `RunViewModel` |
| HU-05 | Monitoreo del guardián | *pendiente (Samuel)* | *pendiente* |
| HU-08 | Alerta recibida | *pendiente (Samuel)* | *pendiente* |
| HU-09 | Mapa de riesgos | `RiskMapScreen` | `RiskMapViewModel` |
| HU-10 | Reportar riesgo | `ReportRiskScreen` | `ReportRiskViewModel` |
| HU-11 | Historial | *pendiente (Samuel)* | *pendiente* |
| Todas | Inicio | `HomeScreen` | `HomeViewModel` |

## Flujo de navegación

`[completar con el diagrama de navegación]`

Flujo principal: Autenticación → Inicio → Guardianes → Preparar recorrido → Recorrido activo → Finalizar recorrido. Desde Inicio también se accede al mapa de riesgos, al reporte de riesgo, al historial y a las invitaciones recibidas.

## Qué está simulado

| Funcionalidad | Solución prevista | En esta entrega |
| --- | --- | --- |
| Autenticación | Firebase Auth | Repositorio mock con usuarios de prueba |
| Ubicación en vivo del corredor | GPS y Firestore | Coordenadas y trazado simulados |
| Detección de caídas | Acelerómetro y giroscopio | Disparo simulado del flujo de alerta |
| Notificaciones a guardianes | Notificaciones push (FCM) | Pantalla de alerta recibida con datos de prueba |
| Mapa de riesgos | Servicio de mapas | Imagen vectorial (`map_background`), con variante para tema oscuro. Sin GPS ni mapa real. |
| Evidencia fotográfica | Cámara y almacenamiento en la nube | Recuadro simulado (`EvidencePlaceholder`); "Tomar foto" y "Galería" solo marcan que hay una foto, no hay cámara real. |
| Contactos | Agenda del teléfono | Lista de contactos de prueba |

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

Versiones utilizadas `[confirmar con el build.gradle.kts del proyecto]`:

| Componente | Versión |
| --- | --- |
| Android Gradle Plugin | 9.1.1 |
| Kotlin | 2.4.0 |
| Gradle | 9.3.1 |
| Compose BOM | 2026.08.00 |
| Navigation 3 | 1.0.1 |

## Capturas de la aplicación

### Guardianes e invitaciones

![Lista de guardianes](assets/guardianes-lista.png)

*Guardianes con sus estados: aceptada, pendiente y rechazada.*

![Seleccionar contactos para invitar](assets/guardianes-seleccionar-contactos.png)

*Selección de contactos con buscador, desde el botón Invitar.*

![Invitaciones recibidas pendientes](assets/invitaciones-pendientes.png)

*Invitaciones recibidas con las acciones Aceptar y Rechazar.*

![Confirmación tras responder una invitación](assets/invitaciones-confirmacion.png)

*Mensaje de confirmación después de aceptar o rechazar.*

![Sin invitaciones pendientes](assets/invitaciones-vacio.png)

*Estado vacío cuando no hay invitaciones por responder.*

### Preparar y realizar el recorrido

![Preparar recorrido](assets/preparar-recorrido.png)

*Selección de tipo de actividad (Correr o Ciclismo) y de los guardianes disponibles para la salida. El GPS y los sensores se simulan en esta entrega.*

![Error sin guardián seleccionado](assets/preparar-recorrido-error.png)

*El recorrido no inicia si no se elige al menos un guardián.*

![Recorrido activo](assets/recorrido-activo.png)

*Tiempo y distancia del recorrido en curso.*

![Cuenta regresiva de la alerta](assets/alerta-cuenta-regresiva.png)

*Ventana de 30 segundos para cancelar una alerta de caída.*

![Alerta enviada a los guardianes](assets/alerta-enviada.png)

*Confirmación de que la alerta llegó a los guardianes.*

![Confirmación para terminar el recorrido](assets/finalizar-recorrido-confirmacion.png)

*Diálogo de confirmación antes de finalizar la sesión.*

![Resumen del recorrido](assets/recorrido-resumen.png)

*Resumen final al terminar el recorrido.*

### Mapa de riesgos

![Mapa de riesgos con leyenda](assets/mapa-riesgos.png)

*Marcadores por categoría y leyenda con el conteo de cada una.*

![Detalle de una zona de riesgo](assets/mapa-detalle-zona.png)

*Panel de detalle al tocar un marcador, con la evidencia y el botón para confirmar.*

### Reportar riesgo

![Formulario de reporte vacío](assets/reporte-vacio.png)

*El botón Enviar reporte está deshabilitado hasta completar el formulario.*

![Error por falta de foto](assets/reporte-error-foto.png)

*Categoría, descripción y ubicación completas, pero sin foto: aparece el aviso de error.*

![Formulario de reporte completo](assets/reporte-completo.png)

*Con la foto agregada, el botón se habilita.*

![Confirmación de reporte enviado](assets/reporte-enviado.png)

*Mensaje de confirmación tras enviar el reporte.*


## Distribución del trabajo

| Integrante | Responsabilidad |
| --- | --- |
| Juan Diego Ariza | `[completar]` |
| Diego Alejandro Mendoza | `[completar]` |
| Samuel Giraldo | `[completar]` |
| Sebastián Peralta | `[completar]` |
