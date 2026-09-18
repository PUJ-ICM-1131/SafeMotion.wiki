# Implementación de UI

Esta página documenta cómo está construida la interfaz de Safe Motion en Android Studio para la Entrega 1 (Diseño). Los textos entre corchetes `[completar]` se llenan cuando el código y los prototipos estén listos.

## Alcance de esta entrega

- Interfaz completa en Jetpack Compose con navegación básica que cubre todos los casos de uso (ver [Casos de uso e historias de usuario](Casos-de-uso-e-historias-de-usuario)).
- Autenticación y servicios de backend simulados con datos mock.
- Prototipos de las pantallas en Figma: `[completar enlace]`. Las capturas están en [Diseño de interfaz y navegación](Diseno-de-interfaz-y-navegacion).
- Video del demo: `[completar enlace]`.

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
| HU-03 | Invitaciones recibidas | `InvitationsScreen` | `InvitationsViewModel` |
| HU-04 | Preparar recorrido | `PrepareRunScreen` | `PrepareRunViewModel` |
| HU-04, HU-06 | Recorrido activo | `ActiveRunScreen` | `ActiveRunViewModel` |
| HU-05 | Monitoreo del guardián | `GuardianMonitorScreen` | `GuardianMonitorViewModel` |
| HU-06, HU-07 | Alerta de incidente | `IncidentAlertScreen` | `IncidentAlertViewModel` |
| HU-08 | Alerta recibida | `ReceivedAlertScreen` | `ReceivedAlertViewModel` |
| HU-09 | Mapa de riesgos | `RiskMapScreen` | `RiskMapViewModel` |
| HU-10 | Reportar riesgo | `ReportRiskScreen` | `ReportRiskViewModel` |
| HU-11 | Historial | `HistoryScreen` | `HistoryViewModel` |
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
| Mapa de riesgos | Servicio de mapas | `[definir: representación estática o mapa]` |
| Evidencia fotográfica | Cámara y almacenamiento en la nube | `[definir]` |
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
| Android Gradle Plugin | 9.3.2 – 9.4.0 |
| Kotlin | 2.4.10 |
| Gradle | 9.5 |
| compileSdk / targetSdk | 37 |
| minSdk | 24 |
| Compose BOM | 2026.02.01 |
| Navigation 3 | 1.1.6 |
| Coil | 3.5.0 |

## Capturas de la aplicación

`[completar: una captura por pantalla implementada]`

## Distribución del trabajo

| Integrante | Responsabilidad |
| --- | --- |
| Juan Diego Ariza | `[completar]` |
| Diego Alejandro Mendoza | `[completar]` |
| Samuel Giraldo | `[completar]` |
| Sebastián Peralta | `[completar]` |