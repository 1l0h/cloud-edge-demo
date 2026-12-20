from datetime import datetime
from typing import List
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Edge-Cloud API")

# Almacenamiento en memoria
metricas: List[dict] = []
alertas: List[dict] = []

class Metrica(BaseModel):
    porcentaje_cpu: float
    porcentaje_ram: float
    muestras: int = 1

class Alerta(BaseModel):
    tipo: str
    valor: float
    mensaje: str

@app.get("/")
def raiz():
    return {
        "estado": "en línea",
        "num_metricas": len(metricas),
        "num_alertas": len(alertas),
        "docs": "/docs",
    }

@app.post("/metricas")
def recibir_metrica(metrica: Metrica):
    entrada = metrica.model_dump()
    entrada["fecha_hora"] = datetime.now().isoformat()
    metricas.append(entrada)
    # Se guardan solo las últimas 50 para no llenar la memoria
    if len(metricas) > 50:
        metricas.pop(0)
    return {"ok": True, "guardado": entrada}

@app.get("/metricas")
def get_metricas():
    return {"total": len(metricas), "datos": metricas}

@app.post("/alertas")
def recibir_alerta(alerta: Alerta):
    entrada = alerta.model_dump()
    entrada["fecha_hora"] = datetime.now().isoformat()
    alertas.append(entrada)
    if len(alertas) > 50:
        alertas.pop(0)
    return {"ok": True, "alerta": entrada}

@app.get("/alertas")
def get_alertas():
    return {"total": len(alertas), "datos": alertas}