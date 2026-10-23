# Modelo de clases

## Evolución del diagrama

### Entrega 1: modelo del dominio

![Diagrama de clases del dominio](assets/diagrama-clases.jpeg)

### Entrega 2: clases conectadas a servicios reales

```mermaid
classDiagram
    class AuthRepository {
        <<interface>>
    }
    class FirebaseAuthRepository
    class AuthViewModel
    AuthRepository <|.. FirebaseAuthRepository
    AuthViewModel --> AuthRepository

    class RunSensorMonitor {
        <<interface>>
    }
    class AndroidRunSensorMonitor
    class IncidentDetector
    class RunViewModel
    RunSensorMonitor <|.. AndroidRunSensorMonitor
    AndroidRunSensorMonitor --> IncidentDetector
    RunViewModel --> RunSensorMonitor

    class LocationRepository
    class EvidencePhotoStorage
    class RiskMapViewModel
    class ReportRiskViewModel
    RiskMapViewModel --> LocationRepository
    ReportRiskViewModel --> LocationRepository
    ReportRiskViewModel --> EvidencePhotoStorage

    class RoutePlannerViewModel
    class OsrmRouteRepository
    class KtorOsrmRouteService
    RoutePlannerViewModel --> LocationRepository
    RoutePlannerViewModel --> OsrmRouteRepository
    OsrmRouteRepository --> KtorOsrmRouteService
```

El modelo original describe el problema completo. Este segundo diagrama muestra las clases que conectamos en la Entrega 2: Firebase, sensores, ubicación, fotos y rutas. Guardianes, alertas recibidas y sesiones compartidas conservan repositorios de prueba.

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
