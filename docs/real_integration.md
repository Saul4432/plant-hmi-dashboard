# Conectar el panel a los datos reales (modbus-ot-bridge + plant-data-historian)

Por defecto este repo usa `SimulatedSource` (autocontenido, sin
dependencias externas) para poder revisarlo, ejecutarlo y testearlo por
su cuenta. Para conectarlo al pipeline real de los otros dos repos:

```
industrial-ot/
  modbus-ot-bridge/
  plant-data-historian/
  plant-hmi-dashboard/   <- aquí
```

```python
import sys
sys.path.insert(0, "../modbus-ot-bridge/src")
sys.path.insert(0, "../plant-data-historian/src")

from soft_plc.server import SoftPLCServer
from historian import connect

from hmi_dashboard.app import create_app
from hmi_dashboard.real_integration import RealBridgeSource

server = SoftPLCServer(port=15020)
server.start()

db = connect(":memory:")  # o un fichero .db para persistir

source = RealBridgeSource(plc_host="127.0.0.1", plc_port=15020, historian_conn=db)
app = create_app(source)
app.run(port=5000)
```

Con esto, el mismo HTML/JS del panel (`templates/index.html`, sin tocar
nada) muestra datos que de verdad pasaron por un servidor Modbus TCP y
quedaron registrados en SQL — exactamente el mismo patrón de "un único
front, distintas fuentes de datos" que se usa en cualquier HMI/SCADA real
frente a distintos PLCs.
