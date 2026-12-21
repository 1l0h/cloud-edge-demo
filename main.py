from datetime import datetime   # Para tener una hora por cada actualización
from typing import List         # Tipado de listas
from fastapi import FastAPI     # Framework web para API REST
from pydantic import BaseModel  # Validación del JSON

# Instancia de la aplicación
app = FastAPI(title="Edge-Cloud API")

# Almacenamiento en memoria
metricas: List[dict] = []
alertas: List[dict] = []

class Metrica(BaseModel):
    # Lo que se espera del post /metricas (si algo viene mal, FastApi devuelve 422)
    porcentaje_cpu: float
    porcentaje_ram: float
    muestras: int = 1

class Alerta(BaseModel):
    # Lo que se espera del post /alertas
    tipo: str
    valor: float
    mensaje: str

@app.get("/")
def raiz():
    # Datos generales para una rápida comprobación de la API
    return {
        "estado": "en línea",
        "num_metricas": len(metricas),
        "num_alertas": len(alertas),
        "docs": "/docs",
    }

@app.post("/metricas")
def recibir_metrica(metrica: Metrica):
    # Convierte la clase Metrica a dict y lo añade al servidor
    entrada = metrica.model_dump()
    entrada["fecha_hora"] = datetime.now().isoformat()
    metricas.append(entrada)

    # Se guardan solo las últimas 50 métricas para no llenar la memoria
    if len(metricas) > 50:
        metricas.pop(0)
    return {"ok": True, "guardado": entrada}

@app.get("/metricas")
def get_metricas():
    # Devuelve las métricas en memoria
    return {"total": len(metricas), "datos": metricas}

@app.post("/alertas")
def recibir_alerta(alerta: Alerta):
    # Registra cualquier alerta generada en los agentes edge
    entrada = alerta.model_dump()
    entrada["fecha_hora"] = datetime.now().isoformat()
    alertas.append(entrada)
    if len(alertas) > 50:
        alertas.pop(0)
    return {"ok": True, "alerta": entrada}

@app.get("/alertas")
def get_alertas():
    # Devuelve las alertas recibidas
    return {"total": len(alertas), "datos": alertas}