# Implementación mono-usuario (Entrega 2)

Esta página documenta las funciones reales que se agregaron a Safe Motion en la Entrega 2. Sobre la interfaz de la Entrega 1 ([Implementación de UI](Implementacion-de-UI)) se conectaron la autenticación, el hardware del teléfono, los sensores, el mapa, la ubicación y el cálculo de rutas. La aplicación funciona para un solo usuario: los datos de los demás (guardianes, alertas, zonas reportadas por otros) siguen siendo de prueba.

## Resumen por requisito

| Requisito | Implementación | Responsable | Estado |
| --- | --- | --- | --- |
| Autenticación | Firebase Authentication con correo y contraseña | Juan Diego Ariza | Completo |
| Hardware | Cámara, galería y almacenamiento interno para la evidencia de los reportes | Diego Alejandro Mendoza | Completo |
| Sensores | Acelerómetro y giroscopio para detectar caídas e inactividad | Sebastián Peralta | Implementado y probado en emulador |
| Mapas y localización | OpenStreetMap (osmdroid) con cuadros de MapTiler y ubicación con FusedLocationProvider | Diego Alejandro Mendoza | Completo |
| Rutas entre dos puntos | OSRM sobre el mismo mapa | Samuel Giraldo | Completo |
| Bono: mapa distinto a Google Maps | OpenStreetMap + MapTiler + OSRM | Todo el equipo | Completo |

## Autenticación

La autenticación usa **Firebase Authentication** con correo y contraseña.

| Elemento | Detalle |
| --- | --- |
| Interfaz | `AuthRepository` define las operaciones; la app usa la implementación `FirebaseAuthRepository`. El repositorio mock de la Entrega 1 se eliminó. |
| Iniciar sesión | `signInWithEmailAndPassword` |
| Registrarse | `createUserWithEmailAndPassword` y luego `updateProfile` para guardar el nombre |
| Recuperar contraseña | `sendPasswordResetEmail` envía un correo para restablecerla |
| Sesión guardada | `restoreSession()` revisa `currentUser` al abrir la app; si ya hay sesión, entra directo a Inicio |
| Cerrar sesión | `signOut()` |
| Errores | Las excepciones de Firebase se traducen a `AuthFailure` (credenciales inválidas, correo ya registrado, contraseña débil, sin red) y la pantalla muestra un mensaje desde `strings.xml` |
| Corrutinas | Las tareas de Firebase se esperan con `await()` (`kotlinx-coroutines-play-services`) dentro del `viewModelScope` de `AuthViewModel` |

El nombre del usuario autenticado se usa como autor de los reportes de riesgo.

## Hardware: cámara, galería y almacenamiento interno

La fotografía es obligatoria para reportar una zona de riesgo (HU-10). En la Entrega 1 era un recuadro simulado; ahora es una foto real.

| Elemento | Implementación |
| --- | --- |
| Cámara | `ActivityResultContracts.TakePicture`. La app crea un archivo vacío y le pasa a la cámara una `Uri` de `FileProvider` para que escriba la foto ahí. |
| Permiso de cámara | `rememberPermissionState(CAMERA)` de Accompanist antes de abrir la cámara. Si el usuario lo niega, se muestra un aviso y puede usar la galería. |
| Galería | `ActivityResultContracts.PickVisualMedia` (selector de fotos de Android). No necesita permiso. |
| Almacenamiento interno | `EvidencePhotoStorage` guarda todas las fotos en `filesDir/evidence`. La foto de la galería se copia ahí en `Dispatchers.IO`, para que el reporte no dependa de que el usuario la borre de su galería. |
| FileProvider | Autoridad `${applicationId}.fileprovider`, configurado en `res/xml/file_paths.xml` para exponer solo la carpeta `evidence/`. |
| Mostrar la foto | `EvidencePhoto` lee el archivo con `BitmapFactory`, lo reduce con `inSampleSize` para no gastar memoria y lo gira según la orientación EXIF (`ExifInterface`). Se ve en el formulario y en el detalle de la zona. |
| Quitar la foto | Al quitarla o cancelar el reporte, el archivo se borra del almacenamiento interno. |

**Flujo:** Reportar riesgo → *Tomar foto* (pide permiso → cámara → foto guardada) o *Galería* (selector → copia interna) → vista previa → Enviar reporte → la foto aparece en el detalle de la zona en el mapa.

En el estado (`ReportRiskUiState`) se guarda `photoPath` y `photoSource` (`CAMERA` o `GALLERY`). La validación de la Entrega 1 se mantiene: sin foto el reporte no se puede enviar.

## Sensores

Al iniciar un recorrido, `RunViewModel` activa `AndroidRunSensorMonitor`. Este registra el acelerómetro y el giroscopio con `SensorManager` y envía sus lecturas a `IncidentDetector`. Si falta alguno de los dos sensores, el monitoreo no se activa y la pantalla muestra su disponibilidad.

Una posible caída requiere un impacto de al menos **24 m/s²** y un giro de al menos **2,5 rad/s**, detectados con una diferencia máxima de un segundo. La inactividad se detecta tras **60 segundos** sin cambios de movimiento suficientes. Estos umbrales son una regla de prueba para el prototipo, no una validación clínica.

Cuando el detector emite un incidente, `RunViewModel` detiene los listeners, abre la pantalla de alerta y comienza la cuenta regresiva de **30 segundos**. Si el corredor cancela, vuelve al recorrido y el monitoreo se registra de nuevo. Si no cancela, el incidente se confirma en `MockRunRepository`; el aviso a guardianes sigue siendo simulado. Los listeners también se liberan al finalizar el recorrido o destruir el ViewModel.

Probamos en el emulador una caída inyectando lecturas de ambos sensores y comprobamos la alerta y su cancelación. Dejando las lecturas estables apareció la alerta de inactividad y se confirmó al terminar la cuenta regresiva. Falta repetir la prueba en un teléfono físico. El monitoreo actual está ligado al recorrido con la app abierta; **no** hay un servicio en primer plano que garantice detección con la pantalla bloqueada.

## Mapas y localización

### Mapa

El mapa de riesgos (HU-09) dejó de ser una imagen y ahora es un mapa real de Bogotá.

| Elemento | Implementación |
| --- | --- |
| Librería | `osmdroid` 6.1.20, dentro de Compose con `AndroidView` (componente `RiskOsmMap`) |
| Cuadros del mapa | MapTiler (estilo *streets-v2*), con una fuente propia que extiende `OnlineTileSourceBase` y agrega la API key |
| Zonas de riesgo | Cada `RiskZone` tiene `latitude` y `longitude` reales. Se dibujan como `Marker` con un pin vectorial (`ic_map_pin`) teñido con el color de su categoría. |
| Selección | Al tocar un pin se abre el detalle de la zona y el mapa se centra en ella con una animación. |
| Créditos | `CopyrightOverlay` muestra "© MapTiler © OpenStreetMap contributors", como piden las licencias. |
| Ajustes | `Configuration.userAgentValue` con un nombre propio de la app y `clipToBounds()` para que el mapa no se dibuje encima de la barra superior al arrastrarlo. |

### Ubicación del usuario

| Elemento | Implementación |
| --- | --- |
| Proveedor | `FusedLocationProviderClient` (`play-services-location` 21.3.0) en `LocationRepository` |
| Lectura | `getCurrentLocation(PRIORITY_HIGH_ACCURACY)`; si no hay lectura nueva, usa `lastLocation` |
| Permiso | `rememberMultiplePermissionsState` de Accompanist con ubicación precisa y aproximada, al abrir el mapa y al tocar el botón de ubicación |
| En el mapa | Un marcador muestra la posición del usuario y el mapa se mueve hacia ella |
| Errores | Si se niega el permiso o no hay ubicación, se muestra un aviso (`LocationNotice`) y el mapa queda centrado en Bogotá |



El estado (`RiskMapUiState`) guarda `userLocation`, `isLocating` y `locationUnavailable`; `RiskMapViewModel` pide la ubicación en una corrutina y la pantalla solo dibuja el resultado.

**Ubicación del reporte:** en Reportar riesgo, el botón *Usar mi ubicación actual* toma las coordenadas del GPS y las convierte en una dirección con `Geocoder` (geocodificación inversa). La zona reportada aparece en el mapa en esa posición. Si el Geocoder no encuentra una dirección, se muestran las coordenadas.

> Para probar en el emulador: *Extended controls → Location* y fijar un punto en Bogotá.

## Rutas entre dos puntos

La planeación de ruta se abre desde **Preparar recorrido** y reutiliza el mapa, el modelo de coordenadas y el repositorio de ubicación implementados para el mapa de riesgos.

| Elemento | Implementación |
| --- | --- |
| Origen | La ubicación actual se obtiene con el mismo `LocationRepository` y se guarda como un `MapPoint`. Si falta el permiso de ubicación, la pantalla lo solicita antes de consultar el GPS. |
| Destino | El usuario toca cualquier punto del `RiskOsmMap`. Un `MapEventsOverlay` convierte el toque en otro `MapPoint` y dibuja un marcador. |
| Perfil | Correr usa el servidor peatonal `routed-foot`; ciclismo usa `routed-bike`. El perfil se puede cambiar con los chips de la pantalla. |
| Servicio de rutas | `KtorOsrmRouteService` consulta el API HTTP de OSRM. `OsrmRouteRepository` arma las coordenadas en el orden requerido `longitud,latitud;longitud,latitud` y transforma la respuesta GeoJSON al modelo de la app. |
| Respuesta | `PlannedRoute` contiene los puntos del trazado, distancia en metros y duración en segundos. La interfaz presenta kilómetros y minutos aproximados. |
| Dibujo | El componente compartido `RiskOsmMap` recibe la lista de puntos y la representa con una `Polyline`; también ajusta el zoom para mostrar el recorrido completo. |
| Estado | `RoutePlannerViewModel` conserva origen, destino, perfil, ruta, indicadores de carga y errores mediante `StateFlow`. Las llamadas de ubicación y red se ejecutan en `viewModelScope`. |
| Navegación | `RoutePlannerRoute` es una ruta serializable de Navigation 3. El perfil inicial se deriva del tipo de actividad elegido en `PrepareRunScreen`. |
| Errores | Se muestran mensajes específicos para permiso negado, GPS no disponible, destino faltante, falta de red, ruta inexistente y respuesta inválida. |

**Flujo:** Preparar recorrido → *Planear ruta* → permitir ubicación → tocar el destino → elegir correr o bicicleta → *Calcular ruta* → visualizar trazado, distancia y tiempo.

Se añadieron pruebas unitarias para los perfiles peatonal y bicicleta, el orden de las coordenadas, respuestas sin ruta, construcción de la petición Ktor y transiciones principales de `RoutePlannerViewModel`.

## Bono: mapa distinto a Google Maps

Safe Motion no usa Google Maps en ninguna parte:

- **Mapa:** OpenStreetMap con la librería osmdroid.
- **Cuadros:** MapTiler. Se eligió porque los servidores públicos de OpenStreetMap bloquean a las aplicaciones (error *Access blocked*) y CARTO ahora pide una API key; MapTiler tiene un plan gratuito con API key.
- **Rutas:** OSRM (Open Source Routing Machine), que trabaja con datos de OpenStreetMap.
- **Ubicación:** FusedLocationProvider de Google Play Services, que solo da las coordenadas del GPS y no es un API de mapas.

## Permisos

Todos los permisos peligrosos se piden en tiempo de ejecución, en el momento en que se necesitan.

| Permiso | Tipo | Dónde se usa |
| --- | --- | --- |
| `INTERNET`, `ACCESS_NETWORK_STATE` | Normal | Firebase, cuadros del mapa y rutas |
| `ACCESS_FINE_LOCATION`, `ACCESS_COARSE_LOCATION` | Peligroso, en tiempo de ejecución | Mapa de riesgos, ubicación del reporte y origen de la planeación de ruta |
| `CAMERA` | Peligroso, en tiempo de ejecución | Tomar foto en Reportar riesgo |

La cámara se declara con `uses-feature android:required="false"`, para que la app se pueda instalar en dispositivos sin cámara (en ese caso se usa la galería).

## Dependencias nuevas

| Dependencia | Versión | Uso |
| --- | --- | --- |
| Firebase BOM (`firebase-auth`) | 35.1.0 | Autenticación |
| `kotlinx-coroutines-play-services` | 1.11.0 | `await()` sobre las tareas de Firebase y de ubicación |
| `org.osmdroid:osmdroid-android` | 6.1.20 | Mapa de OpenStreetMap |
| `com.google.android.gms:play-services-location` | 21.3.0 | Ubicación actual |
| `com.google.accompanist:accompanist-permissions` | 0.37.3 | Permisos en tiempo de ejecución desde Compose |
| Ktor Client (`core`, `okhttp`, `content-negotiation`, `kotlinx-json`) | 3.6.0 | Peticiones HTTPS y decodificación de respuestas de OSRM |

## Qué sigue siendo simulado

| Funcionalidad | En la Entrega 2 |
| --- | --- |
| Guardianes, invitaciones y alertas recibidas | Datos de prueba: la app es mono-usuario y no hay backend compartido |
| Zonas de riesgo de otros usuarios | Repositorio en memoria con 6 zonas de prueba en coordenadas reales; los reportes propios se agregan ahí y se pierden al cerrar la app |
| Notificaciones push a guardianes | No implementadas |
| Contactos | Lista de prueba |

## Comprobación

El 23 de octubre ejecutamos `:app:testDebugUnitTest`, `:app:lintDebug` y `:app:assembleDebug`: pasaron 41 pruebas unitarias, lint no reportó errores y se generó el APK de depuración. En el emulador comprobamos registro con Firebase, mapa y ubicación, rutas a pie y en bicicleta, fotos de cámara y galería guardadas internamente y una alerta activada por lecturas de los dos sensores. La cuenta usada para la prueba se eliminó después.

Queda pendiente probar sensores y permisos en un teléfono físico. El aviso a guardianes no es una notificación real; esa parte se demuestra como simulación.

## Capturas

Capturas tomadas en el emulador (Pixel 9), tema claro.

### Autenticación, mapa y ubicación

<table>
<tr>
<td><img src="assets/e2-login.png" width="200"/><br><sub>Inicio de sesión con Firebase Authentication.</sub></td>
<td><img src="assets/e2-mapa-real.png" width="200"/><br><sub>Mapa de Bogotá con MapTiler y los pines de cada categoría en coordenadas reales.</sub></td>
<td><img src="assets/e2-mapa-ubicacion.png" width="200"/><br><sub>Ubicación actual del usuario (punto azul) obtenida con FusedLocationProvider.</sub></td>
</tr>
</table>

### Evidencia con cámara y galería

<table>
<tr>
<td><img src="assets/e2-reporte-foto.png" width="200"/><br><sub>Reporte con la foto tomada con la cámara o elegida de la galería.</sub></td>
<td><img src="assets/e2-detalle-foto.png" width="200"/><br><sub>Detalle de la zona con la foto guardada en el almacenamiento interno.</sub></td>
</tr>
</table>

### Sensores y rutas

<table>
<tr>
<td><img src="assets/e2-sensores.png" width="200"/><br><sub>Alerta de caída activada al inyectar lecturas de acelerómetro y giroscopio en el emulador.</sub></td>
<td><img src="assets/e2-ruta-osrm.png" width="200"/><br><sub>Ruta para bicicleta calculada con OSRM y dibujada sobre el mapa.</sub></td>
</tr>
</table>
