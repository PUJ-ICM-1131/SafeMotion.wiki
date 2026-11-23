# Casos de uso e historias de usuario

## Evolución del diagrama

### Entrega 1: propuesta completa

[![Diagrama de casos de uso de la Entrega 1](assets/diagrama-casos-de-uso.png)](assets/diagrama-casos-de-uso.png)

### Entrega 2: casos de uso implementados

[![Diagrama de casos de uso de la Entrega 2](assets/e2-casos-de-uso.png)](assets/e2-casos-de-uso.png)

El diagrama mantiene la notación de la Entrega 1 y muestra lo que hace la aplicación al cierre de la Entrega 2. Se agregaron los casos que aparecieron al implementar: registrarse, iniciar sesión, recuperar contraseña y cerrar sesión (antes "Autenticarse"), planear ruta entre dos puntos y obtener ubicación actual. Cada caso tiene un identificador (CU-01 a CU-18) y a la derecha aparecen como actores secundarios los sistemas externos que usa cada uno. Los casos con **borde punteado** se muestran con datos de prueba porque necesitan comunicar dos cuentas.

| Caso de uso | Implementación en la Entrega 2 | Estado |
| --- | --- | --- |
| CU-01 a CU-04: Registrarse, Iniciar sesión, Recuperar contraseña, Cerrar sesión | Firebase Authentication: `createUserWithEmailAndPassword`, `signInWithEmailAndPassword`, `sendPasswordResetEmail` y `signOut`. La sesión se mantiene al reabrir la app. | Real |
| CU-07 Iniciar recorrido | Preparar recorrido → Recorrido activo. Al iniciar se encienden el acelerómetro y el giroscopio. Tiempo y distancia son simulados. | Real (sensores) |
| CU-09 Detectar caída/inactividad | `IncidentDetector`: caída (impacto + giro brusco en menos de 1 s) o 60 s sin movimiento. | Real |
| CU-10 Cancelar alerta en 30 segundos | Cuenta regresiva; si se cancela, el recorrido sigue y los sensores vuelven a escuchar. | Real |
| CU-11 Enviar alerta a guardianes | Si la cuenta llega a cero se registra el incidente y se muestra un aviso simulado. | Datos de prueba |
| CU-08 Planear ruta entre dos puntos | Origen por GPS, destino tocando el mapa; ruta a pie o en bicicleta calculada con OSRM y dibujada sobre el mapa. | Real |
| CU-12 Consultar mapa de riesgo | Mapa de OpenStreetMap con MapTiler, zonas en coordenadas reales; si hay permiso, también muestra la posición del usuario. | Real |
| CU-13 Reportar zona de riesgo | Categoría, descripción, ubicación y foto obligatoria; el pin queda en la posición real. | Real |
| CU-14 Obtener ubicación actual (GPS) | `FusedLocationProviderClient` + `Geocoder`, con el permiso pedido con Accompanist. | Real |
| CU-15 Adjuntar evidencia (cámara o galería) | Cámara con `TakePicture` + `FileProvider`, galería con `PickVisualMedia`; la foto se guarda en el almacenamiento interno. | Real |
| CU-16 Consultar historial de recorridos | Lista de los recorridos finalizados en la sesión y ejemplos. | Real (datos locales) |
| CU-05, CU-06, CU-17, CU-18: Invitar guardianes, Aceptar invitación, Ver ubicación en tiempo real, Recibir alerta | `MockGuardianRepository` y `MockGuardianTrackingRepository`. | Datos de prueba |

### Entrega 3: casos de uso multiusuario

[![Diagrama de casos de uso de la Entrega 3](assets/e3-casos-de-uso.png)](assets/e3-casos-de-uso.png)

Con Cloud Firestore, el corredor y el guardián usan cada uno su cuenta y su teléfono, así que los casos que en la Entrega 2 tenían datos de prueba ahora son reales. Se agregó **CU-19 Publicar ubicación en tiempo real**, que forma parte de iniciar un recorrido, y dos sistemas externos: **Contactos del teléfono** y **Cloud Firestore**. **CU-11 Enviar alerta a guardianes** tiene borde continuo porque registra la alerta en `alerts` y el guardián la recibe en tiempo real. Para que no se crucen las relaciones, CU-07 y CU-10 cambiaron de lugar en el dibujo.

| Caso de uso | Implementación en la Entrega 3 | Estado |
| --- | --- | --- |
| CU-05 Invitar guardianes | Lee los contactos del teléfono (`READ_CONTACTS`), busca la cuenta por teléfono en `users` y crea la invitación en `invitations`. | Real |
| CU-06 Aceptar invitación de guardián | Invitaciones recibidas en tiempo real; aceptar o rechazar cambia el `status` en Firestore. | Real |
| CU-07 Iniciar recorrido | Solo con guardianes aceptados; pide el permiso de ubicación y crea la sesión en `sessions/{id}`. Incluye CU-09 y CU-19. | Real |
| CU-19 Publicar ubicación en tiempo real | `requestLocationUpdates` cada 5 s; actualiza `lastLocation`, distancia y tiempo y agrega el trazado en `points`. | Real |
| CU-17 Ver ubicación en tiempo real | El guardián escucha la sesión y su trazado en el mapa; si no llegan posiciones en 2 minutos, la ve como interrumpida. | Real |
| CU-18 Recibir alerta | El guardián escucha la colección `alerts` y ve el tipo, la hora y la ubicación del incidente. | Real |
| CU-11 Enviar alerta a guardianes | Al terminar la cuenta regresiva crea la alerta en `alerts`; el guardián recibe la actualización en tiempo real y una notificación local si la app sigue activa y tiene permiso. | Real |

## Actores

### Corredor o ciclista

Es el usuario principal. Se autentica, invita guardianes, inicia recorridos, consulta el historial, revisa el mapa comunitario, reporta zonas de riesgo y puede cancelar una falsa alarma.

### Guardián

En la propuesta completa, se autentica, acepta invitaciones, consulta la ubicación del corredor en tiempo real y recibe alertas. En la Entrega 2 estas pantallas usan datos de prueba; aún no hay comunicación entre dos cuentas.

### Sistema

Representa la detección automática ejecutada por el teléfono durante un recorrido con la app abierta. Analiza acelerómetro y giroscopio para identificar caídas o periodos anormales de inactividad. No se ha implementado monitoreo con la pantalla bloqueada.

## Relaciones principales

- **Detectar caída/inactividad** inicia la cuenta regresiva; al llegar a cero, se confirma un aviso simulado para los guardianes.
- **Cancelar alerta** detiene la cuenta regresiva de 30 segundos y evita confirmar el aviso cuando se trata de una falsa alarma.
- **Reportar zona de riesgo** incluye **Adjuntar evidencia fotográfica** para respaldar el reporte comunitario.

## Historias de usuario derivadas

| ID | Historia |
| --- | --- |
| HU-01 | Como corredor, quiero autenticarme para acceder de forma segura a mis recorridos y guardianes. |
| HU-02 | Como corredor, quiero invitar contactos de confianza para que puedan acompañarme durante una sesión. |
| HU-03 | Como guardián, quiero aceptar o rechazar una invitación para controlar quién comparte su ubicación conmigo. |
| HU-04 | Como corredor, quiero iniciar un recorrido para activar el seguimiento y la detección de incidentes. |
| HU-05 | Como guardián, quiero ver la ubicación en tiempo real para conocer el estado del corredor. |
| HU-06 | Como sistema, quiero detectar una caída o inactividad para iniciar automáticamente el protocolo de alerta. |
| HU-07 | Como corredor, quiero cancelar una alerta dentro de 30 segundos para evitar notificaciones por falsas alarmas. |
| HU-08 | Como guardián, quiero recibir una alerta con la ubicación del incidente para responder oportunamente. |
| HU-09 | Como corredor, quiero consultar zonas de riesgo antes de salir para planear una ruta más segura. |
| HU-10 | Como corredor, quiero reportar una zona de riesgo con fotografía para ayudar a la comunidad. |
| HU-11 | Como corredor, quiero consultar mi historial para revisar las sesiones realizadas. |

## Trazabilidad: historias de usuario → pantallas

Cada historia se cubre con una o más pantallas del prototipo y de la app. Los nombres de pantalla corresponden a la tabla de [Diseño de interfaz y navegación](Diseno-de-interfaz-y-navegacion); el detalle técnico está en [Implementación de UI](Implementacion-de-UI).

La tabla nació para la interfaz de la Entrega 1. En la Entrega 2 ya son reales Firebase Auth, los sensores, la ubicación del mapa y reportes, la cámara, la galería y las rutas. El seguimiento del recorrido y las acciones del guardián siguen con datos de prueba.

| ID | Historia | Pantalla(s) | Criterios de aceptación |
| --- | --- | --- | --- |
| HU-01 | Autenticarse | Autenticación | • Permite ingresar y registrarse.<br>• Muestra un mensaje de error si hay campos vacíos o credenciales incorrectas.<br>• Ofrece la opción de recuperar el acceso.<br>• Un ingreso exitoso lleva a Inicio. |
| HU-02 | Invitar contactos de confianza | Guardianes | • Muestra una lista de contactos para elegir.<br>• Al invitar, el contacto aparece con estado *pendiente*.<br>• Cada invitación muestra su estado (pendiente, aceptada o rechazada). |
| HU-03 | Aceptar o rechazar una invitación (guardián) | Invitaciones recibidas | • Muestra quién envía la invitación.<br>• Ofrece las acciones Aceptar y Rechazar.<br>• Tras responder, la invitación cambia de estado y sale de la lista de pendientes. |
| HU-04 | Iniciar un recorrido | Preparar recorrido → Recorrido activo | • Permite elegir el tipo de actividad (correr o ciclismo).<br>• Exige seleccionar al menos un guardián.<br>• Al iniciar, muestra tiempo, distancia y estado del GPS, de los sensores y de los guardianes conectados.<br>• Pide confirmación explícita antes de finalizar el recorrido. |
| HU-05 | Ver la ubicación en tiempo real (guardián) | Monitoreo del guardián | • Muestra la ubicación del corredor, el trazado y el estado de la sesión.<br>• Indica cuándo la sesión ha finalizado. |
| HU-06 | Detectar caída o inactividad (sistema) | Recorrido activo → Alerta de incidente | • Cuando se detecta un incidente, la app abre automáticamente la Alerta de incidente sin que el usuario haga nada.<br>• En la Entrega 2 lo disparan el acelerómetro y el giroscopio; quedan botones de simulación para la demostración. |
| HU-07 | Cancelar una alerta dentro de 30 segundos | Alerta de incidente | • Muestra una cuenta regresiva visible de 30 segundos.<br>• El botón de cancelar es grande e inequívoco.<br>• Si se cancela, vuelve a Recorrido activo y no se confirma el aviso.<br>• Si la cuenta llega a cero, se confirma el aviso simulado. |
| HU-08 | Recibir una alerta con la ubicación del incidente (guardián) | Alerta recibida | • Muestra el tipo de incidente, la hora y la última ubicación.<br>• Da acceso al mapa desde la alerta. |
| HU-09 | Consultar zonas de riesgo antes de salir | Mapa de riesgos (también desde Preparar recorrido) | • Muestra los puntos reportados en el mapa.<br>• Al seleccionar un punto, muestra su categoría, descripción y evidencia fotográfica. |
| HU-10 | Reportar una zona de riesgo con fotografía | Reportar riesgo | • Pide categoría (mala iluminación, inseguridad, vía en mal estado o tráfico pesado), descripción y ubicación.<br>• La fotografía es obligatoria: sin foto no se puede enviar.<br>• Al enviar, confirma con un mensaje y vuelve a la pantalla anterior. |
| HU-11 | Consultar el historial de recorridos | Historial | • Lista los recorridos finalizados con su información básica (fecha, duración y distancia).<br>• Se puede desplazar la lista cuando hay muchos recorridos. |
