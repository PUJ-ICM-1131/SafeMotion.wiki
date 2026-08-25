# Modelo de clases

![Diagrama de clases del dominio](assets/diagrama-clases.jpeg)

El modelo representa las entidades del problema independientemente de la tecnología utilizada para implementar la aplicación.

## Clases principales

| Clase | Responsabilidad |
| --- | --- |
| `Usuario` | Agrupa los datos comunes de todas las personas registradas. |
| `Corredor` | Representa al usuario que inicia recorridos, invita guardianes y reporta riesgos. |
| `Guardian` | Representa al contacto que acompaña una sesión y recibe alertas. |
| `Invitacion` | Registra la solicitud y el consentimiento del guardián. |
| `Recorrido` | Entidad central de la sesión deportiva. |
| `Ubicacion` | Almacena los puntos GPS capturados durante un recorrido o asociados a un evento. |
| `LecturaSensor` | Conserva aceleración y rotación utilizadas para detectar incidentes. |
| `Incidente` | Registra una caída o inactividad detectada durante el recorrido. |
| `Alerta` | Representa la notificación enviada cuando el incidente no es cancelado. |
| `ZonaRiesgo` | Describe un punto peligroso reportado por la comunidad. |
| `Evidencia` | Conserva la fotografía que respalda un reporte de riesgo. |

## Decisiones del modelo

- `Usuario` es la clase base de `Corredor` y `Guardian`; los roles tienen comportamientos diferentes y una persona puede desempeñar ambos.
- `Invitacion` es una entidad propia para registrar el consentimiento antes de compartir ubicaciones.
- Un corredor puede realizar varios recorridos.
- `Recorrido` compone una o más ubicaciones y captura múltiples lecturas de sensores.
- Un incidente puede generar cero o una alerta: si el corredor cancela durante la ventana de 30 segundos, no se envía.
- Una zona de riesgo se localiza en una ubicación y contiene una o más evidencias fotográficas.

## Tipos enumerados

- `TipoActividad`: correr, ciclismo.
- `EstadoInvitacion`: pendiente, aceptada, rechazada.
- `EstadoRecorrido`: en curso, finalizado, interrumpido.
- `TipoIncidente`: caída, inactividad.
- `EstadoAlerta`: enviada, recibida, atendida.
- `CategoriaRiesgo`: mala iluminación, inseguridad, vía en mal estado, tráfico pesado.

