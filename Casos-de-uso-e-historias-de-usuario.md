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

