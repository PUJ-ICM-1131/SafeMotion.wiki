# Implementación multiusuario (Entrega 3)

En la Entrega 3 Safe Motion pasa de una app mono-usuario a una app **multiusuario**: el corredor y su guardián usan cada uno su cuenta y su teléfono, y se comunican en tiempo real a través de **Cloud Firestore**. La demostración se hace con dos emuladores: uno es el corredor que se desplaza y el otro es el guardián que lo sigue en el mapa.

La implementación de la Entrega 2 (autenticación, cámara, galería, sensores, mapa y rutas) está en [Implementación mono-usuario](Implementacion-mono-usuario).

## Resumen por requisito

| Requisito | Implementación | Responsable | Estado |
| --- | --- | --- | --- |
| Base de datos dinámica y múltiples usuarios | Cloud Firestore: perfiles, invitaciones entre cuentas, sesiones y alertas, con reglas de seguridad | Juan Diego Ariza | `[completar]` |
| Seguimiento en tiempo real (corredor) | Sesión en `sessions/{id}`, posición con `requestLocationUpdates`, distancia real y trazado en `points` | Diego Alejandro Mendoza | Completo |
| Seguimiento en tiempo real (guardián) | Monitoreo en vivo de la sesión sobre el mapa de OpenStreetMap y alerta recibida desde `alerts` | Juan Diego Ariza | `[completar]` |
| Notificaciones | Documento en `alerts`, canal de notificaciones y permiso `POST_NOTIFICATIONS` | Sebastián Peralta | `[completar]` |
| Servicios externos (REST) | OSRM para rutas entre dos puntos | Samuel Giraldo | Completo (Entrega 2) |
| Acceso a hardware | Cámara, galería, almacenamiento interno, contactos, acelerómetro, giroscopio y GPS | Todo el equipo | `[completar]` |

## Base de datos y múltiples usuarios

`[Pendiente: Juan Diego Ariza]`

- Colecciones `users` e `invitations` y cómo se relacionan dos cuentas por el teléfono.
- Reglas de seguridad (`firestore.rules`).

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
| `RunTrackingRepository` | Interfaz con `startSession()`, `publishPosition()` y `finishSession()` |
| `FirestoreRunTrackingRepository` | Escribe la sesión y el trazado en Firestore con el esquema de arriba |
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

`[Pendiente: Juan Diego Ariza]`

## Notificaciones

`[Pendiente: Sebastián Peralta]`

## Servicios externos (REST)

`[Pendiente]`. Las rutas con OSRM se documentaron en [Implementación mono-usuario](Implementacion-mono-usuario#rutas-entre-dos-puntos).

## Acceso a hardware

`[Pendiente]`

| Hardware | Uso | Entrega |
| --- | --- | --- |
| Cámara, galería y almacenamiento interno | Evidencia de los reportes de riesgo | 2 |
| Acelerómetro y giroscopio | Detección de caídas e inactividad | 2 |
| GPS | Mapa, reportes, rutas y seguimiento en tiempo real | 2 y 3 |
| Contactos | Elegir a quién invitar como guardián | 3 |
