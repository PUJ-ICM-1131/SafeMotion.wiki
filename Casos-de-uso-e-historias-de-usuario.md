# Casos de uso e historias de usuario

![Diagrama de casos de uso](assets/diagrama-casos-de-uso.png)

## Actores

### Corredor o ciclista

Es el usuario principal. Se autentica, invita guardianes, inicia recorridos, consulta el historial, revisa el mapa comunitario, reporta zonas de riesgo y puede cancelar una falsa alarma.

### Guardián

Se autentica, acepta invitaciones, consulta la ubicación del corredor en tiempo real y recibe alertas.

### Sistema

Representa la detección automática ejecutada por el teléfono. Analiza acelerómetro y giroscopio en segundo plano para identificar caídas o periodos anormales de inactividad.

## Relaciones principales

- **Detectar caída/inactividad** incluye **Enviar alerta automática** cuando el incidente se confirma.
- **Cancelar alerta** extiende la detección durante la ventana de 30 segundos y evita el envío cuando se trata de una falsa alarma.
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

En esta entrega la autenticación, el backend, el GPS y los sensores se simulan con datos mock, por lo que los criterios se describen desde lo que el usuario ve y hace en la interfaz.

| ID | Historia | Pantalla(s) | Criterios de aceptación |
| --- | --- | --- | --- |
| HU-01 | Autenticarse | Autenticación | • Permite ingresar y registrarse.<br>• Muestra un mensaje de error si hay campos vacíos o credenciales incorrectas.<br>• Ofrece la opción de recuperar el acceso.<br>• Un ingreso exitoso lleva a Inicio. |
| HU-02 | Invitar contactos de confianza | Guardianes | • Muestra una lista de contactos para elegir.<br>• Al invitar, el contacto aparece con estado *pendiente*.<br>• Cada invitación muestra su estado (pendiente, aceptada o rechazada). |
| HU-03 | Aceptar o rechazar una invitación (guardián) | Invitaciones recibidas | • Muestra quién envía la invitación.<br>• Ofrece las acciones Aceptar y Rechazar.<br>• Tras responder, la invitación cambia de estado y sale de la lista de pendientes. |
| HU-04 | Iniciar un recorrido | Preparar recorrido → Recorrido activo | • Permite elegir el tipo de actividad (correr o ciclismo).<br>• Exige seleccionar al menos un guardián.<br>• Al iniciar, muestra tiempo, distancia y estado del GPS, de los sensores y de los guardianes conectados.<br>• Pide confirmación explícita antes de finalizar el recorrido. |
| HU-05 | Ver la ubicación en tiempo real (guardián) | Monitoreo del guardián | • Muestra la ubicación del corredor, el trazado y el estado de la sesión.<br>• Indica cuándo la sesión ha finalizado. |
| HU-06 | Detectar caída o inactividad (sistema) | Recorrido activo → Alerta de incidente | • Cuando se detecta un incidente, la app abre automáticamente la Alerta de incidente sin que el usuario haga nada.<br>• En esta entrega la detección se dispara de forma simulada. |
| HU-07 | Cancelar una alerta dentro de 30 segundos | Alerta de incidente | • Muestra una cuenta regresiva visible de 30 segundos.<br>• El botón de cancelar es grande e inequívoco.<br>• Si se cancela, vuelve a Recorrido activo y no se envía alerta.<br>• Si la cuenta llega a cero, se envía la alerta y se muestra la confirmación. |
| HU-08 | Recibir una alerta con la ubicación del incidente (guardián) | Alerta recibida | • Muestra el tipo de incidente, la hora y la última ubicación.<br>• Da acceso al mapa desde la alerta. |
| HU-09 | Consultar zonas de riesgo antes de salir | Mapa de riesgos (también desde Preparar recorrido) | • Muestra los puntos reportados en el mapa.<br>• Al seleccionar un punto, muestra su categoría, descripción y evidencia fotográfica. |
| HU-10 | Reportar una zona de riesgo con fotografía | Reportar riesgo | • Pide categoría (mala iluminación, inseguridad, vía en mal estado o tráfico pesado), descripción y ubicación.<br>• La fotografía es obligatoria: sin foto no se puede enviar.<br>• Al enviar, confirma con un mensaje y vuelve a la pantalla anterior. |
| HU-11 | Consultar el historial de recorridos | Historial | • Lista los recorridos finalizados con su información básica (fecha, duración y distancia).<br>• Se puede desplazar la lista cuando hay muchos recorridos. |