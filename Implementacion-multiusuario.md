# Implementación multiusuario (Entrega 3)

En la Entrega 3 Safe Motion pasa de una app mono-usuario a una app **multiusuario**: el corredor y su guardián usan cada uno su cuenta y su teléfono, y se comunican en tiempo real a través de **Cloud Firestore**. La demostración se hace con dos emuladores: uno es el corredor que se desplaza y el otro es el guardián que lo sigue en el mapa.

La implementación de la Entrega 2 (autenticación, cámara, galería, sensores, mapa y rutas) está en [Implementación mono-usuario](Implementacion-mono-usuario).

## Resumen por requisito

| Requisito | Implementación | Responsable | Estado |
| --- | --- | --- | --- |
| Base de datos dinámica y múltiples usuarios | Cloud Firestore: perfiles, invitaciones entre cuentas, sesiones y alertas, con reglas de seguridad | Juan Diego Ariza | Completo |
| Seguimiento en tiempo real (corredor) | Sesión en `sessions/{id}`, posición con `requestLocationUpdates`, distancia real y trazado en `points` | Diego Alejandro Mendoza | Completo |
| Seguimiento en tiempo real (guardián) | Monitoreo en vivo de la sesión sobre el mapa de OpenStreetMap y alerta recibida desde `alerts` | Juan Diego Ariza | Completo |
| Notificaciones | Alerta real en `alerts`, canales para alertas e invitaciones y permiso `POST_NOTIFICATIONS` | Sebastián Peralta | Completo |
| Servicios externos (REST) | OSRM para rutas entre dos puntos | Samuel Giraldo | Completo |
| Acceso a hardware | Cámara, galería, almacenamiento interno, contactos, acelerómetro, giroscopio y GPS | Todo el equipo | Completo |

## Base de datos y múltiples usuarios

Safe Motion usa **Cloud Firestore** como base de datos en la nube. Cada persona tiene su propia cuenta de Firebase Authentication y los datos que comparten (invitaciones, recorridos y alertas) se escuchan **en tiempo real** con `snapshots()`: cuando un teléfono escribe, el otro recibe el cambio sin recargar.

### Colecciones

| Colección | Qué guarda | Quién escribe | Quién lee |
| --- | --- | --- | --- |
| `users/{uid}` | Perfil: `name`, `email`, `phone`, `phoneKey` | El dueño de la cuenta | Cualquier usuario autenticado (para encontrar contactos por teléfono) |
| `invitations/{id}` | `fromUid`, `fromName`, `fromPhone`, `toUid`, `toName`, `toPhone`, `status`, `createdAt`, `respondedAt` | Quien invita la crea; quien la recibe la responde | Solo quien la envía y quien la recibe |
| `sessions/{id}` | Recorrido en tiempo real del corredor | El corredor | El corredor y sus guardianes |
| `sessions/{id}/points/{p}` | Trazado del recorrido | El corredor | El corredor y sus guardianes |
| `alerts/{id}` | Alerta de caída o inactividad | El corredor | El corredor y sus guardianes |

### Cómo se relacionan dos cuentas

1. **Registro:** además de crear la cuenta en Firebase Authentication, `FirebaseAuthRepository.register()` guarda el perfil en `users/{uid}` con el teléfono y su `phoneKey`: los últimos 10 dígitos sin espacios, guiones ni indicativo `+57`, para que `+57 300 111 2233` y `3001112233` sean el mismo número.
2. **Contactos del teléfono:** en **Guardianes → Invitar**, la app pide el permiso `READ_CONTACTS` con Accompanist y `ContactsRepository` lee los contactos con número usando el `ContentResolver` de `ContactsContract`.
3. **Invitar:** por cada contacto elegido, `FirestoreGuardianRepository.invite()` busca en `users` un perfil con el mismo `phoneKey`. Si lo encuentra, crea un documento en `invitations` con `status: "PENDING"`; si el contacto no tiene cuenta, se le avisa al usuario. Una invitación rechazada se puede volver a enviar.
4. **Responder:** el invitado ve sus invitaciones pendientes en **Invitaciones recibidas** (consulta en vivo por `toUid` y `status`) y las acepta o rechaza con `respond()`, que cambia `status` a `ACCEPTED` o `REJECTED`.
5. **Guardianes:** la pantalla Guardianes del que invitó escucha sus invitaciones por `fromUid` y ve el estado cambiar en tiempo real. Las aceptadas son los guardianes que puede elegir al iniciar un recorrido.

Las consultas no usan `orderBy`, para no necesitar índices compuestos en Firestore: las listas se ordenan en el código.

### Reglas de seguridad

Las reglas están en `firestore.rules` y se publican en la consola de Firebase. Todas exigen un usuario autenticado y, además:

- **`users`:** cualquiera puede leer un perfil, pero solo el dueño lo puede escribir.
- **`invitations`:** solo la ven quien la envía y quien la recibe. Solo se puede crear con `fromUid` igual al usuario y en estado `PENDING`. Quien la envía solo puede cambiar `status` y `createdAt` (para reenviarla); quien la recibe solo `status` y `respondedAt` (para responderla).
- **`sessions` y `points`:** los lee el corredor y los uid que están en `guardianUids`; solo el corredor (`runnerUid`) los crea y actualiza.
- **`alerts`:** las crea el corredor y las leen él y sus guardianes.

Así, aunque todos los datos están en la misma base, un usuario no puede ver los recorridos de personas que no lo eligieron como guardián.

## Seguimiento en tiempo real: lado del corredor

Cuando el corredor inicia un recorrido, la app crea una **sesión** en Firestore y la actualiza con su posición cada pocos segundos. Los guardianes que eligió escuchan esa sesión en tiempo real y lo ven moverse en el mapa sin recargar nada.

### Flujo

```mermaid
sequenceDiagram
    actor C as Corredor (emulador A)
    participant App as SafeMotion (A)
    participant GPS as FusedLocationProvider
    participant FS as Cloud Firestore
    actor G as Guardián (emulador B)

    C->>App: Preparar recorrido: elige guardianes aceptados
    C->>App: Iniciar recorrido
    App->>App: Pide permiso de ubicación (Accompanist)
    App->>FS: Crea sessions/{id} con status ACTIVE
    App->>GPS: requestLocationUpdates (cada 5 s)
    loop Mientras dura el recorrido
        GPS-->>App: Nueva posición
        App->>App: Suma la distancia (Location.distanceBetween)
        App->>FS: Actualiza lastLocation, updatedAt, distanceKm y elapsedSeconds
        App->>FS: Agrega un punto en sessions/{id}/points
        FS-->>G: La sesión y el trazado se actualizan en vivo
    end
    C->>App: Finalizar recorrido
    App->>GPS: removeLocationUpdates
    App->>FS: status FINISHED
```

### 1. Guardianes aceptados

En **Preparar recorrido** ya no aparecen guardianes de prueba. `RunViewModel.loadGuardians()` escucha en tiempo real las invitaciones del usuario (`FirestoreGuardianRepository.guardians()`) y deja solo las que están en estado `ACCEPTED`. Cada guardián se identifica por el **uid** de su cuenta (`Guardian.uid`, que sale del campo `toUid` de la invitación), y ese uid es el que se guarda en la sesión.

Si el usuario no tiene ningún guardián aceptado, la pantalla muestra un aviso y un botón para invitar uno.

### 2. Iniciar el recorrido

1. La pantalla pide el permiso de ubicación con Accompanist (`rememberMultiplePermissionsState`), igual que el mapa de riesgos. Si se niega, se muestra un aviso y el recorrido no inicia.
2. `FirestoreRunTrackingRepository.startSession()` lee el perfil del corredor en `users/{uid}` (nombre y teléfono) y crea el documento con un id automático (`sessions.document()`).
3. El `sessionId` queda en `RunUiState`. Lo usan las alertas del recorrido para saber a qué sesión pertenecen.
4. Si Firestore no responde (sin red o sin permiso), el recorrido no inicia y se muestra *"No pudimos iniciar el recorrido"*.

### 3. Publicar la posición

| Elemento | Implementación |
| --- | --- |
| Solicitud | `LocationRequest.Builder(Priority.PRIORITY_HIGH_ACCURACY, 5_000L).setMinUpdateIntervalMillis(3_000L)` |
| Escucha | `LocationCallback` + `requestLocationUpdates`, envueltos en un `callbackFlow` dentro de `LocationRepository.positions()` |
| Apagado | Al terminar el recorrido se deja de recolectar el Flow y `awaitClose` llama a `removeLocationUpdates`, así el GPS no queda encendido |
| Distancia | Se suma `Location.distanceBetween` entre la posición nueva y la última contada. Los saltos de menos de 3 m se ignoran como ruido del GPS |
| Tiempo | Un reloj de un segundo en `RunViewModel`. El tiempo y la distancia ya no salen de datos simulados |
| Escritura | `publishPosition()` usa un **batch** de Firestore: actualiza la sesión y agrega el punto del trazado en una sola operación |
| Sin red | Las escrituras no esperan respuesta: Firestore las guarda en el teléfono y las sube cuando vuelve la conexión |

Aunque el corredor esté quieto, cada posición actualiza `updatedAt`. Si pasan más de 2 minutos sin actualizarse, el guardián ve la sesión como *Interrumpida*.

### 4. Terminar el recorrido

Al confirmar **Finalizar recorrido** se detienen el GPS y el reloj, la sesión pasa a `status: "FINISHED"` con el tiempo y la distancia finales, y el recorrido se guarda en el historial.

### Esquema en Firestore

`sessions/{sessionId}`

| Campo | Tipo | Valor |
| --- | --- | --- |
| `runnerUid` | String | uid del corredor (lo exigen las reglas para crear y actualizar) |
| `runnerName` | String | nombre del perfil `users/{uid}` |
| `runnerPhone` | String | teléfono del perfil `users/{uid}` |
| `guardianUids` | Array\<String\> | uid de los guardianes aceptados que eligió |
| `activity` | String | `RUNNING` o `CYCLING` |
| `status` | String | `ACTIVE` al iniciar, `FINISHED` al terminar |
| `startedAt` | Timestamp | `FieldValue.serverTimestamp()` |
| `updatedAt` | Timestamp | `FieldValue.serverTimestamp()` en cada posición |
| `lastLocation` | GeoPoint | última posición del GPS |
| `distanceKm` | Double | distancia acumulada |
| `elapsedSeconds` | Long | tiempo transcurrido |

`sessions/{sessionId}/points/{auto}`: un documento por cada posición en la que el corredor se movió al menos 3 m.

| Campo | Tipo |
| --- | --- |
| `location` | GeoPoint |
| `at` | Timestamp (`serverTimestamp()`) |

### Clases

| Clase | Responsabilidad |
| --- | --- |
| `PositionTracker` | Interfaz con `positions(): Flow<MapPoint>` y `distanceMeters()`. El ViewModel depende de ella y no del GPS |
| `LocationRepository` | Implementa `PositionTracker` con `FusedLocationProviderClient` |
| `RunTrackingRepository` | Interfaz con `startSession()`, `publishPosition()`, `finishSession()` y `createAlert()` |
| `FirestoreRunTrackingRepository` | Escribe la sesión, el trazado y las alertas en Firestore |
| `RunViewModel` | Coordina guardianes, sesión, GPS, reloj, sensores y alertas. Expone `sessionId` y `currentLocation` en `RunUiState` |

Las pruebas de `RunViewModelTest` usan versiones falsas del GPS y de Firestore. Comprueban que solo se puedan elegir guardianes aceptados, que se cree una sola sesión, que el recorrido no inicie si Firestore falla, que los saltos pequeños no sumen distancia y que el GPS se apague al terminar.

### Cómo probarlo

1. Dos emuladores, cada uno con su cuenta y su teléfono.
2. En A: **Guardianes → Invitar** y elegir a B (su número debe estar en los contactos de A). En B: **Invitaciones recibidas → Aceptar**.
3. En A: **Preparar recorrido**, elegir a B e **Iniciar**.
4. En A: *Extended controls → Location → Routes*, cargar una ruta y darle **Play**.
5. En B: **Inicio → Sesión que acompaño**. Se ve el punto moviéndose, el trazado, el tiempo y la distancia.

### Capturas

<table>
<tr>
<td><img src="assets/e3-preparar-recorrido.png" width="200"/><br><sub>Preparar recorrido con el guardián aceptado.</sub></td>
<td><img src="assets/e3-recorrido-activo.png" width="200"/><br><sub>Corredor (emulador A) con el GPS activo, el tiempo y la distancia reales.</sub></td>
<td><img src="assets/e3-guardian-siguiendo.png" width="200"/><br><sub>Guardián (emulador B) siguiendo el recorrido en el mapa.</sub></td>
</tr>
</table>

<img src="assets/e3-firestore-sesion.png" width="600"/><br><sub>Documento de la sesión y su trazado en la consola de Firebase.</sub>

## Seguimiento en tiempo real: lado del guardián

El guardián no tiene que recargar nada: la pantalla **Sesión que acompaño** escucha en vivo la sesión que escribe el corredor.

| Elemento | Implementación |
| --- | --- |
| Repositorio | `FirestoreGuardianTrackingRepository`, con las constantes `SESSIONS`, `POINTS` y `ALERTS` que comparte con el lado del corredor |
| Sesiones que acompaña | `monitoredSessions()` consulta `sessions` con `whereArrayContains("guardianUids", uid)` |
| Sesión en vivo | `session(id)` combina con `combine` dos `snapshots()`: el documento de la sesión y su subcolección `points`, ordenada por `at` en el código |
| Cuál mostrar | `MonitoringViewModel` muestra la sesión en curso; si no hay ninguna, la última que terminó. Con `flatMapLatest` cambia de sesión sin dejar escuchas abiertas |
| Mapa | El mismo `RiskOsmMap` de OpenStreetMap y MapTiler: dibuja el trazado con una `Polyline` y la última posición del corredor |
| Datos | Nombre, actividad, estado, tiempo, distancia y "Última actualización hace X segundos" |
| Dirección | La última posición se convierte en dirección con el `Geocoder` de `LocationRepository`, como máximo cada 30 s para no saturarlo |
| Interrumpida | Si la sesión sigue `ACTIVE` pero `updatedAt` tiene más de 2 minutos, se muestra **Interrumpida** en rojo: el teléfono del corredor dejó de publicar (sin señal, sin batería o app cerrada) |
| Llamar | El botón **Llamar a…** abre el marcador con el teléfono del corredor (`ACTION_DIAL`), sin iniciar la llamada |

### Alerta recibida

`ReceivedAlertViewModel` escucha la colección `alerts` con `whereArrayContains("guardianUids", uid)`, así que una alerta aparece en el teléfono del guardián en cuanto el corredor la confirma. La pantalla muestra el tipo de incidente (posible caída o inactividad), la hora, la dirección de la ubicación y si el recorrido sigue en curso, con un acceso al monitoreo de esa sesión. Inicio también muestra cuántas alertas tiene el guardián.

### Capturas

<table>
<tr>
<td><img src="assets/e3-invitaciones.png" width="200"/><br><sub>Invitación recibida de otra cuenta, lista para aceptar.</sub></td>
<td><img src="assets/e3-guardian-siguiendo.png" width="200"/><br><sub>Guardián siguiendo el recorrido en vivo, con el trazado y la dirección.</sub></td>
</tr>
</table>

## Notificaciones

Al cumplirse los 30 segundos de la alerta sin cancelación, `RunViewModel` llama a `FirestoreRunTrackingRepository.createAlert()`. Este escribe `alerts/{alertId}` con los datos que ya lee la pantalla del guardián. El identificador se genera al detectar el incidente y se conserva al reintentar, para evitar duplicar el documento. La pantalla solo confirma el envío cuando Firestore termina la escritura; si esta falla, muestra **Reintentar envío**.

### Esquema de la alerta

`alerts/{alertId}`

| Campo | Tipo | Origen y uso |
| --- | --- | --- |
| `sessionId` | String | Sesión activa del corredor; permite abrir su recorrido |
| `runnerUid` | String | Cuenta que crea la alerta; la exigen las reglas de Firestore |
| `runnerName`, `runnerPhone` | String | Perfil guardado en la sesión; se muestran al guardián |
| `guardianUids` | Array de String | Guardianes elegidos para esa sesión; determina quién puede leer la alerta |
| `type` | String | `FALL` o `INACTIVITY` |
| `location` | GeoPoint, opcional | Último GPS disponible; si no hay posición, la alerta se guarda sin este campo |
| `createdAt` | Timestamp | Hora asignada por Firestore al crear el documento |

La invitación se guarda en `invitations/{id}` con `toUid`, `fromName`, `status: PENDING` y `createdAt`. El teléfono del destinatario escucha las invitaciones pendientes dirigidas a su uid. El esquema completo de esta colección está en [Base de datos y múltiples usuarios](#base-de-datos-y-múltiples-usuarios).

### Flujo entre los dos teléfonos

| Paso | Corredor | Firestore | Guardián |
| --- | --- | --- | --- |
| 1 | Detecta caída o inactividad; puede cancelar durante 30 s | — | — |
| 2 | Confirma y crea `alerts/{alertId}` | Guarda los datos de la sesión y la ubicación | La consulta `whereArrayContains("guardianUids", uid)` recibe el documento |
| 3 | Ve la confirmación o puede reintentar | — | Si la app sigue activa y tiene permiso, muestra una notificación. Al tocarla se abre la app y puede consultar **Alerta de incidente** |

```mermaid
sequenceDiagram
    participant C as Corredor
    participant F as Firestore
    participant G as Guardián
    C->>C: 30 s sin cancelar
    C->>F: Crear alerts/{alertId}
    F-->>C: Escritura confirmada
    F-->>G: Nuevo documento en alerts
    G->>G: Notificación del sistema
    G->>G: Consultar alerta y ubicación
```

```mermaid
flowchart LR
    A[Invitación PENDING en Firestore] --> B[Escucha del guardián]
    C[Alerta confirmada en alerts] --> B
    B --> D{Permiso de notificaciones}
    D -- Concedido --> E[Canal Invitaciones o Alertas]
    D -- Denegado --> F[Consulta desde Inicio]
    E --> G[Notificación local]
    G --> F
```

`SafeMotionApplication` mantiene dos escuchas de Firestore mientras el proceso de la app está activo: alertas dirigidas al uid autenticado e invitaciones con estado `PENDING` dirigidas al mismo uid. `NewDocumentTracker` compara `createdAt` con el inicio de la escucha: así puede avisar por un documento nuevo aunque llegue en la primera respuesta, sin avisar por documentos históricos. Recuerda los documentos ya vistos para evitar repetir el aviso por una actualización; una invitación rechazada y enviada de nuevo cambia su `createdAt` y puede volver a notificar. Si una escucha falla, se registra el error y se vuelve a conectar.

En Android 8 o superior se crean los canales **Alertas de guardianes** (alta importancia) e **Invitaciones** (importancia normal). En Android 13 o superior `MainActivity` solicita `POST_NOTIFICATIONS` después del inicio de sesión. Al tocar una notificación se abre Safe Motion; las alertas y las invitaciones también quedan consultables desde Inicio si se deniega ese permiso.

**Alcance:** estas son notificaciones locales generadas por las escuchas de Firestore mientras el proceso de la aplicación sigue vivo, incluso si la actividad está en segundo plano. Si Android cierra el proceso, la alerta permanece en Firestore y aparece en la app al abrirla, pero no llega una notificación del sistema hasta que la app vuelva a estar activa. Para avisos con la app completamente cerrada haría falta un servicio de envío remoto, como FCM con un backend.

### Comprobación con dos teléfonos

1. Iniciar sesión con cuentas diferentes en A (corredor) y B (guardián). En B, conceder el permiso de notificaciones y mantener Safe Motion abierta o minimizada.
2. Desde A, invitar a B. Comprobar en B la notificación **Nueva invitación** y la invitación en **Invitaciones recibidas**; aceptarla.
3. Desde A, iniciar un recorrido con B, simular una caída y dejar que la cuenta llegue a cero. Comprobar el documento `alerts/{alertId}` en Firestore y la notificación **Alerta de…** en B. En **Alerta de incidente**, comprobar tipo, hora y última ubicación.
4. Repetir con otro incidente y cancelarlo antes de cero. No debe aparecer un nuevo documento ni una notificación.

Las pruebas automáticas `RunViewModelTest` cubren confirmación, cancelación y reintento; `NewDocumentTrackerTest` cubre detección de documentos nuevos y reinvitaciones.

### Evidencia visual

Estas capturas se tomaron en un emulador Android con la versión actual de Safe Motion y una cuenta temporal de guardián. Se crearon una invitación y una alerta de prueba en Firestore con otra cuenta temporal; la app del guardián recibió ambos documentos por sus escuchas y mostró las notificaciones del sistema. La invitación se aceptó desde la app antes de crear la alerta.

<table>
<tr>
<td><a href="assets/e3-notificacion-invitacion.png"><img src="assets/e3-notificacion-invitacion.png" width="210"/></a><br><sub>Notificación de invitación en el emulador del guardián.</sub></td>
<td><a href="assets/e3-notificacion-alerta.png"><img src="assets/e3-notificacion-alerta.png" width="210"/></a><br><sub>Notificación de posible caída recibida desde Firestore.</sub></td>
<td><a href="assets/e3-alerta-recibida.png"><img src="assets/e3-alerta-recibida.png" width="210"/></a><br><sub>Detalle de la alerta: tipo, hora y última ubicación.</sub></td>
</tr>
</table>

La prueba de capturas verifica la recepción en el guardián. La alerta de prueba se creó directamente en Firestore, por lo que estas imágenes no documentan la detección automática del incidente ni la cuenta de 30 segundos en el teléfono del corredor. `RunViewModelTest` comprueba esas transiciones en las pruebas automáticas. La captura anterior de [Invitaciones recibidas](assets/e3-invitaciones.png) muestra la pantalla de la aplicación. Las imágenes `alerta-enviada.png` y `alerta-recibida.png` corresponden a la simulación de la Entrega 2.

## Servicios externos (REST)

La planeación de rutas consume el API REST de **OSRM** (Open Source Routing Machine), que calcula caminos sobre los datos de OpenStreetMap. Se abre desde **Preparar recorrido → Planear ruta**: el origen es la ubicación actual y el destino se elige tocando el mapa.

| Elemento | Implementación |
| --- | --- |
| Servidor | `routing.openstreetmap.de`, con un perfil para cada actividad: `routed-foot` (correr) y `routed-bike` (ciclismo) |
| Petición | `GET /route/v1/driving/{lng},{lat};{lng},{lat}?overview=full&geometries=geojson&steps=false`. OSRM pide las coordenadas en orden longitud, latitud |
| Cliente HTTP | **Ktor** (`KtorOsrmRouteService`) con el motor OkHttp, tiempos de espera de 10 a 15 s y `ContentNegotiation` con kotlinx.serialization para leer el JSON |
| Respuesta | Se decodifica en `OsrmResponseDto` → `OsrmRouteDto` (distancia en metros, duración en segundos y geometría GeoJSON) |
| Modelo de la app | `OsrmRouteRepository` convierte la respuesta en `PlannedRoute`: lista de `MapPoint`, distancia y duración |
| En pantalla | `RiskOsmMap` dibuja la ruta con una `Polyline`, ajusta el zoom para verla completa y muestra los kilómetros y minutos aproximados |
| Errores | Sin red, sin ruta posible o respuesta inválida se traducen a `RouteFailure` y la pantalla muestra un mensaje para cada caso |

Además del API de rutas, la app usa otros servicios externos: los cuadros del mapa de **MapTiler** (HTTP con API key), **Firebase Authentication** y **Cloud Firestore** para las cuentas y los datos compartidos, y el **Geocoder** de Android para convertir coordenadas en direcciones. Ninguno es Google Maps.

Las pruebas `KtorOsrmRouteServiceTest` y `OsrmRouteRepositoryTest` usan un cliente de Ktor falso (`ktor-client-mock`) para comprobar la URL de la petición, el orden de las coordenadas, los dos perfiles y las respuestas sin ruta.

<img src="assets/e2-ruta-osrm.png" width="200"/><br><sub>Ruta en bicicleta calculada con OSRM y dibujada sobre el mapa.</sub>

## Acceso a hardware

Los permisos peligrosos se piden en tiempo de ejecución cuando se necesitan: ubicación, cámara y contactos con Accompanist; notificaciones con `ActivityResultContracts.RequestPermission` después de iniciar sesión. Si se niega un permiso, la app sigue funcionando sin esa función.

| Hardware | API | Permiso | Dónde se usa | Entrega |
| --- | --- | --- | --- | --- |
| Cámara | `ActivityResultContracts.TakePicture` con una Uri de `FileProvider` | `CAMERA` | Foto de evidencia en Reportar riesgo | 2 |
| Galería | `ActivityResultContracts.PickVisualMedia` (selector de fotos de Android) | No necesita | Elegir una foto existente para el reporte | 2 |
| Almacenamiento interno | `EvidencePhotoStorage` guarda las fotos en `filesDir/evidence` | No necesita | Las fotos del reporte quedan en la app aunque se borren de la galería | 2 |
| Contactos | `ContactsRepository` lee `ContactsContract` con el `ContentResolver` | `READ_CONTACTS` | Elegir a quién invitar como guardián | 3 |
| Notificaciones | `NotificationManager` y dos canales | `POST_NOTIFICATIONS` en Android 13 o superior | Avisar al guardián de alertas e invitaciones mientras el proceso está activo | 3 |
| Acelerómetro | `SensorManager`, `Sensor.TYPE_ACCELEROMETER` | No necesita | Detectar el impacto de una caída | 2 |
| Giroscopio | `SensorManager`, `Sensor.TYPE_GYROSCOPE` | No necesita | Detectar el giro brusco de una caída | 2 |
| GPS | `FusedLocationProviderClient` (`getCurrentLocation` y `requestLocationUpdates`) | `ACCESS_FINE_LOCATION`, `ACCESS_COARSE_LOCATION` | Mapa de riesgos, ubicación del reporte, origen de las rutas y seguimiento en tiempo real | 2 y 3 |

En la Entrega 3 se agregó el acceso a los **contactos**: en **Guardianes → Invitar**, la app pide `READ_CONTACTS` con `rememberPermissionState`, lee los contactos que tienen número y deja una sola entrada por teléfono. Con ese número se busca si la persona ya tiene cuenta en Safe Motion.

Los sensores se registran solo mientras hay un recorrido activo (`SENSOR_DELAY_GAME`) y se liberan al terminar, al confirmar una alerta o al cerrar la app. El detalle de la cámara, la galería, el almacenamiento y los sensores está en [Implementación mono-usuario](Implementacion-mono-usuario).

<table>
<tr>
<td><img src="assets/e2-reporte-foto.png" width="200"/><br><sub>Reporte con la foto tomada con la cámara o elegida de la galería.</sub></td>
<td><img src="assets/e2-sensores.png" width="200"/><br><sub>Alerta de caída activada por el acelerómetro y el giroscopio.</sub></td>
</tr>
</table>
