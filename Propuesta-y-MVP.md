# Propuesta y MVP

## Motivación

En Bogotá, corredores y ciclistas suelen entrenar solos por disponibilidad de tiempo. Las salidas en horarios de baja visibilidad aumentan la exposición a caídas, robos y malestares súbitos que pueden pasar desapercibidos. Las soluciones manuales, como compartir ubicación por WhatsApp o avisar al salir y regresar, dependen de que la persona pueda reaccionar.

## Producto

Safe Motion es una aplicación móvil nativa para Android orientada al acompañamiento y la seguridad durante sesiones deportivas. El usuario inicia un recorrido e invita a guardianes de confianza. Durante la sesión, los guardianes pueden consultar su ubicación; paralelamente, los sensores del teléfono permiten detectar una caída o inactividad anormal.

## Alcance

### Incluye

- Registro y autenticación de usuarios.
- Invitación y aceptación de guardianes.
- Inicio y finalización de recorridos.
- Seguimiento por GPS durante la sesión.
- Detección automática de caída o inactividad.
- Cancelación de falsas alarmas durante una ventana de 30 segundos.
- Notificación a guardianes cuando se confirma un incidente.
- Consulta y reporte de zonas de riesgo con evidencia fotográfica.
- Historial de recorridos.

### No incluye

- Métricas deportivas avanzadas o planes de entrenamiento.
- Personal propio de seguridad o respuesta de emergencia.
- Sustitución de la Policía o de las líneas de emergencia.
- Monitoreo permanente fuera de una sesión activa.

## Elementos diferenciadores

1. **Detección automática:** la alerta no depende de que el usuario pueda usar el teléfono.
2. **Información local:** la comunidad construye un mapa de riesgos para corredores y ciclistas.
3. **Acompañamiento en vivo:** los guardianes consultan la sesión sin preguntar constantemente por la ubicación.

## Usuarios

- **Corredor o ciclista:** persona de 18 a 45 años que entrena sola, especialmente en horarios de madrugada o noche.
- **Guardián:** familiar, pareja o contacto de confianza que acompaña la sesión a distancia.

## Lean Canvas resumido

| Dimensión | Definición |
| --- | --- |
| Problema | Incidente sin aviso, ruta incierta y falta de visibilidad para el guardián. |
| Propuesta de valor | Tranquilidad mediante monitoreo automático y acompañamiento en vivo. |
| Solución | Sesión con GPS, sensores y alertas, guardianes y mapa comunitario. |
| Ventaja | La seguridad es el producto central y utiliza información local. |
| Canales | Clubes deportivos, eventos, redes sociales y comunidades de running o ciclismo. |
| Métricas | Precisión de detección, falsas alarmas, latencia, batería y tiempo de respuesta. |
| Sostenibilidad | Modelo freemium como hipótesis futura; backend y mapas como costos principales. |

## Flujo del MVP

1. **Preparar:** crear la cuenta y configurar guardianes.
2. **Iniciar:** comenzar el recorrido y activar GPS.
3. **Monitorear:** compartir la ubicación durante la sesión.
4. **Detectar:** analizar sensores en segundo plano.
5. **Responder:** cancelar una falsa alarma o notificar a los guardianes.

El criterio principal de éxito es que una alerta confirmada llegue con una ubicación útil sin exigir una acción del corredor durante el incidente.

Este flujo describe el objetivo del producto. En la Entrega 2 los sensores se leen con la app abierta, mientras que el seguimiento compartido y los avisos a guardianes continúan simulados; el monitoreo con pantalla bloqueada queda para una etapa posterior.

## Requisitos técnicos propuestos

| Requisito | Implementación propuesta | Función |
| --- | --- | --- |
| Hardware | Cámara, contactos y almacenamiento | Evidencia fotográfica e invitación de guardianes. |
| Sensores | Acelerómetro y giroscopio | Detección de caída o inactividad. |
| Ubicación | GPS, mapas y rutas | Seguimiento y zonas de riesgo. |
| Mensajería | Notificaciones push | Aviso al guardián. |
| Backend | Firebase Auth, Firestore, Storage y FCM | Cuentas, sesiones, evidencias y alertas. |
| API REST | Maps Platform / Places | Mapas, rutas y puntos de interés. |

[Descargar la propuesta formal en PDF](assets/Propuesta-Proyecto-Movil.pdf)


## Qué cambió respecto a la propuesta inicial

El alcance del proyecto no cambió: sigue siendo la app de acompañamiento y seguridad para corredores y ciclistas solitarios descrita en la primera propuesta. Lo que se precisó en cada entrega:

### Entrega 1: Diseño

- Se agregaron pantallas de apoyo que no estaban detalladas en el documento original pero cubren los mismos casos de uso: selección de contactos para invitar guardianes, invitaciones recibidas y el resumen final de un recorrido.
- El mapa de riesgos se mostró con una imagen simulada y la evidencia fotográfica con un recuadro, sin usar la cámara del dispositivo.
- La autenticación y los datos de guardianes, recorridos y zonas de riesgo usaron repositorios mock, según lo permitido para esa entrega.

### Entrega 2: Implementación mono-usuario

- **Mapas:** la propuesta contemplaba Google Maps Platform. Se reemplazó por OpenStreetMap (osmdroid) con cuadros de MapTiler, y las rutas se calculan con OSRM. Ambos servicios trabajan con datos abiertos y no requieren facturación.
- **Autenticación:** se conectó Firebase Authentication con correo y contraseña. Firestore, Storage y FCM quedan para la entrega multiusuario.
- **Evidencia fotográfica:** se toma con la cámara o se elige de la galería y se guarda en el almacenamiento interno del teléfono, en lugar de la nube.
- **Ubicación:** el mapa muestra la posición real del usuario y cada reporte de riesgo se ubica con el GPS y su dirección.
- **Sensores:** la detección de caídas e inactividad usa el acelerómetro y el giroscopio mientras la app está abierta.
- **Pantalla nueva:** *Planear ruta*, desde Preparar recorrido, para calcular el camino a pie o en bicicleta hasta un destino.
- **Siguen simulados:** guardianes, invitaciones, monitoreo, alertas recibidas y contactos, porque requieren varios usuarios conectados.

[Descargar la propuesta formal en PDF](assets/Propuesta-Proyecto-Movil.pdf)
