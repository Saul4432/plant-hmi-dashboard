# plant-hmi-dashboard

Panel de operador tipo SCADA/HMI-lite: gauge de nivel del depósito,
estado de la bomba, banner de alarma que se pone en rojo cuando toca, y
un registro de eventos recientes — con auto-refresco cada segundo
mediante una API JSON. Flask + HTML/JS plano, sin frameworks de
frontend, a propósito: el objetivo es demostrar el diseño de una pantalla
de operador y el flujo de datos detrás de ella, no tooling de JS.

Cuarta pieza de mi ruta IT-OT, y la que conecta explícitamente con
"participación en proyectos de digitalización y optimización de
operaciones" — es literalmente eso: convertir lecturas de un PLC en una
pantalla que un operario puede mirar de un vistazo.

## Diseño: la fuente de datos es intercambiable

`PlantDataSource` es un Protocol con dos métodos (`read_status()`,
`recent_events()`). Por defecto el repo usa `SimulatedSource`
(autocontenido, para que se pueda revisar y testear sin clonar nada más),
pero el mismo HTML/JS y las mismas rutas Flask sirven datos reales del
pipeline completo (`modbus-ot-bridge` + `plant-data-historian`) sin tocar
una línea de la plantilla — ver `docs/real_integration.md`. Es el mismo
patrón de inversión de dependencias que cualquier HMI/SCADA real usa para
hablar con PLCs de fabricantes distintos sin reescribir la pantalla.

## Cómo verificarlo

```bash
pip install -r requirements.txt
pytest -v
```

**10 tests en verde** (lógica de la fuente simulada + rutas Flask/API con
un `test_client`, incluido el caso de alarma activa).

## Ejecutarlo de verdad

```bash
cd src
FLASK_APP=hmi_dashboard.app python -c "
from hmi_dashboard.app import create_app
from hmi_dashboard.simulated_source import SimulatedSource
app = create_app(SimulatedSource(level_pct=20.0))
app.run(debug=True, port=5000)
"
```

Y abrir `http://localhost:5000` — el gauge y el estado se refrescan solos
cada segundo llamando a `/api/status`.
