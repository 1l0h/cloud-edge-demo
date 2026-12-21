# Prototipo Edge-Cloud: Monitorización de Recursos

Prototipo sencillo para demostrar la relación entre **Edge Computing** y **Cloud Computing**.
Un agente local (nodo *Edge*) lee el uso de CPU y RAM del equipo y envía los datos a una API REST desplegada en la nube (**FastAPI** en **Render**).

## Requisitos

* **Mínimo Python 3.10** (equipo del nodo *Edge*).
* Conexión a internet para comunicarse con la API en la nube (el agente incluye soporte *offline*).
* Librerías de Python para el nodo *Edge*:
  * `psutil` (lectura de CPU y RAM).
  * `requests` (envío de peticiones).

## Estructura

* `main.py` — API REST con FastAPI desplegada en Render.
* `requirements.txt` — Dependencias del backend (`fastapi`, `uvicorn`, `pydantic`).
* `agente/agente_edge.py` — Agente local, recoge métricas, detecta picos de CPU y gestiona la cola *offline*.
* `agente/cola_pendiente.json` — Archivo para guardar datos pendientes cuando no hay conexión.

## Instalación nodo Edge

1. Abre una terminal y sitúate en la carpeta del agente.

2. Instala las dependencias:
   ```bash
   pip install psutil requests
   ```

3. Ejecuta el agente:
   ```bash
   python agente_edge.py
   ```

## Comprobación

El agente:
* Hace lecturas cada **2 segundos** y envía la media a la nube cada **15 segundos**.
* Si el % de CPU supera el umbral configurado, se envía una alerta.
* Puedes consultar los datos en:
  * Estado: `https://cloud-edge-demo.onrender.com/`
  * Métricas: `https://cloud-edge-demo.onrender.com/metricas`
  * Alertas: `https://cloud-edge-demo.onrender.com/alertas`
  * Documentación: `https://cloud-edge-demo.onrender.com/docs`

> **Nota:** El servicio en el plan gratuito de Render se duerme tras unos minutos sin tráfico.
Conviene abrir la URL principal un minuto antes de probarlo para que responda al instante.