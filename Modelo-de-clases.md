# Modelo de clases

## Evolución del diagrama

### Entrega 1: modelo del dominio

[![Diagrama de clases del dominio](assets/diagrama-clases.jpeg)](assets/diagrama-clases.jpeg)

### Entrega 2: clases implementadas en la aplicación

El diagrama de la Entrega 1 describe el dominio del problema. En la Entrega 2 ese modelo se convirtió en código Kotlin con la arquitectura **Pantalla (Compose) → ViewModel → Repositorio → servicio** (Firebase, sensores, GPS, cámara u OSRM). Para que se pueda leer, el modelo se divide en cinco diagramas, uno por módulo de la app.

**Convenciones:** se usa la misma notación del diagrama de la Entrega 1. `«E»` marca un `enum class`, `«interface»` un contrato que la app implementa y `«object»` un *singleton* de Kotlin. Las clases que empiezan por `Mock` siguen con datos de prueba porque la app aún es mono-usuario. Las fuentes de los diagramas (PlantUML) están en `assets/uml/` para poder editarlos.

#### 1. Autenticación (Firebase Authentication)

[![Diagrama de clases de autenticación](assets/e2-clases-1-autenticacion.png)](assets/e2-clases-1-autenticacion.png)

`FirebaseAuthRepository` traduce las excepciones de Firebase a `AuthFailure` (o `null` si la operación salió bien), así el ViewModel no depende de Firebase. `currentUser` también lo leen `HomeViewModel` y `MockRiskRepository` para mostrar el nombre y firmar los reportes.

#### 2. Recorrido y sensores (acelerómetro y giroscopio)

[![Diagrama de clases del recorrido y los sensores](assets/e2-clases-2-recorrido-sensores.png)](assets/e2-clases-2-recorrido-sensores.png)

`AndroidRunSensorMonitor` registra los dos sensores en el `SensorManager` solo mientras el recorrido está activo y le pasa cada lectura a `IncidentDetector`. Cuando el detector reconoce una caída (impacto + giro brusco en menos de 1 s) o inactividad (60 s sin movimiento), emite un `IncidentType` y `RunViewModel` abre la alerta con la cuenta regresiva de 30 s. El tiempo y la distancia del recorrido siguen saliendo de `MockRunRepository`.

#### 3. Mapa, ubicación, cámara y galería

[![Diagrama de clases de mapa, ubicación, cámara y galería](assets/e2-clases-3-mapa-ubicacion-camara.png)](assets/e2-clases-3-mapa-ubicacion-camara.png)

- **Ubicación:** `LocationRepository` usa `FusedLocationProviderClient` para la posición y `Geocoder` para convertirla en una dirección (geocodificación inversa).
- **Cámara y galería:** `EvidencePhotoStorage` crea el archivo en `filesDir/evidence`, entrega una `Uri` de `FileProvider` a la cámara y copia ahí la foto elegida en la galería.
- **Mapa:** `RiskOsmMap` es el composable que envuelve el `MapView` de osmdroid con los cuadros de MapTiler. Lo reutilizan el mapa de riesgos y el planeador de rutas.
- **Permisos:** las pantallas los piden con Accompanist antes de llamar a los ViewModels.

#### 4. Rutas entre dos puntos (OSRM)

[![Diagrama de clases de rutas entre dos puntos](assets/e2-clases-4-rutas.png)](assets/e2-clases-4-rutas.png)

El origen es la ubicación real del usuario (`LocationRepository`) y el destino se elige tocando el mapa. `KtorOsrmRouteService` llama al servidor OSRM de OpenStreetMap con el perfil a pie o en bicicleta; `OsrmRouteRepository` convierte la respuesta JSON en un `PlannedRoute`, que el mapa dibuja como `Polyline`.

#### 5. Guardianes, monitoreo e historial (datos de prueba)

[![Diagrama de clases de guardianes, monitoreo e historial](assets/e2-clases-5-guardianes.png)](assets/e2-clases-5-guardianes.png)

Estas funciones necesitan comunicar dos cuentas (corredor y guardián), así que se dejaron con repositorios en memoria hasta la entrega multi-usuario.

#### De la Entrega 1 a la Entrega 2

| Entrega 1 (dominio) | Entrega 2 (código) | Estado |
| --- | --- | --- |
| `Usuario` | `AppUser` + `AuthRepository` / `FirebaseAuthRepository` | Real (Firebase Auth) |
| `Corredor` | El usuario autenticado (`FirebaseAuthRepository.currentUser`) | Real |
| `Guardian`, `Invitacion` | `Guardian`, `Contact`, `ReceivedInvitation`, `InvitationStatus` | Datos de prueba |
| `Recorrido` | `RunSession` (en curso) y `CompletedRun` (finalizado) | Tiempo y distancia simulados |
| `Ubicacion` | `MapPoint` + `LocationRepository` | Real (GPS y Geocoder) |
| `LecturaSensor` | Las lecturas no se guardan: `AndroidRunSensorMonitor` las procesa al vuelo en `IncidentDetector` | Real (acelerómetro y giroscopio) |
| `Incidente` | `IncidentType` y `ConfirmedIncident` | Real (detección por sensores) |
| `Alerta` | `ReceivedAlert` | Datos de prueba |
| `ZonaRiesgo` | `RiskZone` con `latitude` y `longitude` | Coordenadas reales; zonas de otros usuarios de prueba |
| `Evidencia` | `RiskEvidence` con `photoPath` + `EvidencePhotoStorage` | Real (cámara, galería y almacenamiento interno) |
| *(nueva)* | `PlannedRoute`, `RouteRepository`, `OsrmRouteService` | Real (OSRM) |

### Entrega 3: clases multiusuario

En la Entrega 3 cambian tres de los cinco módulos: la autenticación guarda un perfil público en Firestore, el recorrido publica la posición en tiempo real y los guardianes dejan los datos de prueba para trabajar con Firestore. Los módulos 3 (mapa, ubicación, cámara y galería) y 4 (rutas) no cambian. Se usa la misma notación de la Entrega 2; `«documento»` marca un documento de Firestore.

#### 1. Autenticación con perfil en Firestore

[![Diagrama de clases de autenticación de la Entrega 3](assets/e3-clases-1-autenticacion.png)](assets/e3-clases-1-autenticacion.png)

`AppUser` ahora tiene el `uid` de la cuenta y `register()` recibe el teléfono. Al registrarse, `FirebaseAuthRepository` guarda el perfil en `users/{uid}` con el teléfono y su `phoneKey`, para que otras cuentas puedan encontrar al usuario desde sus contactos.

#### 2. Recorrido, sensores y seguimiento en tiempo real

[![Diagrama de clases del recorrido, los sensores y el seguimiento](assets/e3-clases-2-recorrido-seguimiento.png)](assets/e3-clases-2-recorrido-seguimiento.png)

`RunViewModel` recibe tres dependencias nuevas, todas como interfaces para poder probarlo con versiones falsas:

- `GuardianRepository`: los guardianes con invitación `ACCEPTED`, que se muestran como `RunGuardian` identificados por su uid.
- `RunTrackingRepository`: crea la sesión en `sessions/{id}`, publica cada posición y la marca como finalizada. La implementa `FirestoreRunTrackingRepository`.
- `PositionTracker`: entrega las posiciones del GPS como un `Flow<MapPoint>` y mide la distancia entre dos puntos. La implementa `LocationRepository` con `requestLocationUpdates`.

`RunUiState` guarda el `sessionId` y la posición actual, y `MockRunRepository` ya no simula el tiempo ni la distancia: `updateProgress()` guarda los valores que calcula el ViewModel con el GPS.

#### 5. Guardianes, monitoreo y alertas con Firestore

[![Diagrama de clases de guardianes, monitoreo y alertas](assets/e3-clases-5-guardianes.png)](assets/e3-clases-5-guardianes.png)

Los repositorios en memoria se reemplazaron por dos interfaces con implementación en Firestore: `GuardianRepository` (`FirestoreGuardianRepository`) para las invitaciones entre cuentas y `GuardianTrackingRepository` (`FirestoreGuardianTrackingRepository`) para escuchar las sesiones y alertas en tiempo real. `ContactsRepository` lee los contactos del teléfono y `Guardian` incluye el `uid` de la cuenta del guardián. `MonitoredSession` trae la ruta completa, la última posición y la hora de la última actualización, con la que `statusAt()` decide si la sesión está interrumpida.

##### Complemento: alerta y notificaciones de la Entrega 3

```mermaid
classDiagram
    class RunViewModel {
        +simulateIncident(type)
        +cancelAlert()
        +retryAlert()
    }
    class RunTrackingRepository {
        +createAlert(alertId, sessionId, guardianUids, type, location)
    }
    class FirestoreRunTrackingRepository
    class CloudFirestore
    class SafeMotionApplication
    class FirestoreNotificationObserver {
        +start()
    }
    class NewDocumentTracker {
        +newIds(documents)
    }
    RunViewModel --> RunTrackingRepository : crea alerta al confirmar
    RunTrackingRepository <|.. FirestoreRunTrackingRepository
    FirestoreRunTrackingRepository --> CloudFirestore : escribe alerts
    FirestoreNotificationObserver --> CloudFirestore : escucha alerts e invitations
    FirestoreNotificationObserver --> NewDocumentTracker : evita duplicados
    SafeMotionApplication --> FirestoreNotificationObserver : inicia escuchas
```

`RunViewModel` conserva un identificador de alerta durante los reintentos. `FirestoreRunTrackingRepository` crea `alerts/{alertId}`. En el teléfono del guardián, `FirestoreNotificationObserver` escucha nuevas alertas e invitaciones y publica una notificación local si tiene permiso. El [esquema de `alerts` y el flujo entre teléfonos](Implementacion-multiusuario#notificaciones) están en la página de implementación.

#### De la Entrega 2 a la Entrega 3

| Entrega 1 (dominio) | Entrega 3 (código) | Cambio respecto a la Entrega 2 |
| --- | --- | --- |
| `Usuario` | `AppUser` con `uid` + perfil `users/{uid}` | El perfil con teléfono se guarda en Firestore |
| `Guardian`, `Invitacion` | `Guardian` con `uid`, `GuardianRepository`, `FirestoreGuardianRepository`, `ContactsRepository` | De datos de prueba a invitaciones reales entre cuentas |
| `Recorrido` | `RunSession` + documento `sessions/{id}` con `RunTrackingRepository` | Tiempo y distancia reales, publicados en tiempo real |
| `Ubicacion` | `MapPoint`, `PositionTracker`, puntos en `sessions/{id}/points` | Seguimiento continuo con `requestLocationUpdates` |
| `Alerta` | `RunTrackingRepository.createAlert()` escribe `alerts/{id}`; `ReceivedAlert` se lee con `GuardianTrackingRepository` | Escritura y lectura compartidas en tiempo real |

El modelo de la Entrega 1 representa las entidades principales del problema y sus relaciones, independientemente de la tecnología utilizada para implementar la aplicación.

## Clases principales

| Clase | Responsabilidad |
| --- | --- |
| `Usuario` | Agrupa los datos comunes de todas las personas registradas. |
| `Corredor` | Representa al usuario que realiza recorridos, invita guardianes y reporta zonas de riesgo. |
| `Guardian` | Representa al contacto que acompaña una sesión y recibe alertas. |
| `Invitacion` | Registra la solicitud y el consentimiento del guardián. |
| `Recorrido` | Representa una sesión deportiva realizada por un corredor. |
| `Ubicacion` | Almacena los puntos GPS registrados durante un recorrido o asociados a un evento. |
| `LecturaSensor` | Conserva los datos de aceleración y rotación capturados durante un recorrido. |
| `Incidente` | Registra una caída o inactividad detectada durante el recorrido. |
| `Alerta` | Representa la notificación generada a partir de un incidente y enviada al guardián. |
| `ZonaRiesgo` | Describe un punto peligroso reportado por la comunidad. |
| `Evidencia` | Conserva la fotografía que respalda un reporte de riesgo. |

## Decisiones del modelo

- `Usuario` es la clase base de `Corredor` y `Guardian`; ambos comparten información común, pero tienen responsabilidades diferentes y una persona puede desempeñar ambos roles.

- `Invitacion` es una entidad propia porque permite registrar la solicitud realizada por el corredor, el estado de la invitación y la respuesta del guardián antes de compartir información.

- Un `Corredor` puede realizar cero o varios `Recorrido`.

- Un `Recorrido` se compone de una o más `Ubicacion`, que permiten representar el trazado GPS de la actividad.

- Un `Recorrido` puede capturar cero o varias `LecturaSensor`, utilizadas para registrar aceleración y rotación durante la actividad.

- Un `Recorrido` puede registrar varios `Incidente`, los cuales representan situaciones como caídas o periodos de inactividad.

- Cada `Incidente` ocurre en una `Ubicacion`, permitiendo conocer el punto donde se produjo el evento.

- Un `Incidente` puede generar cero o una `Alerta`. Si el corredor cancela el incidente durante la ventana de 30 segundos, la alerta no se genera.

- Una `Alerta` notifica al `Guardian` correspondiente para que pueda reaccionar ante el incidente.

- Una `ZonaRiesgo` se localiza en una `Ubicacion` y puede contener una o varias `Evidencia` fotográficas que respaldan el reporte.

- Un `Corredor` puede reportar varias `ZonaRiesgo` y también enviar varias `Invitacion` a guardianes.

## Tipos enumerados

- `TipoActividad`: correr, ciclismo.

- `EstadoInvitacion`: pendiente, aceptada, rechazada.

- `EstadoRecorrido`: en curso, finalizado, interrumpido.

- `TipoIncidente`: caída, inactividad.

- `EstadoAlerta`: enviada, recibida, atendida.

- `CategoriaRiesgo`: mala iluminación, inseguridad, vía en mal estado, tráfico pesado.
