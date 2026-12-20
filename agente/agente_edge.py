import json
import time
from pathlib import Path
import psutil
import requests

URL = "https://cloud-edge-demo.onrender.com"
ARCHIVO_COLA = Path("cola_pendiente.json")

INTERVALO_LOCAL = 2     # Segundos entre lecturas locales
INTERVALO_ENVIO = 15    # Cada cuántos seg. se manda la media a la nube
UMBRAL_CPU = 80.0       # % CPU para alerta
COOLDOWN_ALERTA = 20    # Segundos mín. entre alertas iguales

def cargar_cola() -> list[dict]:
    if not ARCHIVO_COLA.exists():
        return []
    try:
        return json.loads(ARCHIVO_COLA.read_text(encoding="utf-8"))
    except Exception:
        return []

def guardar_cola(cola: list[dict]) -> None:
    ARCHIVO_COLA.write_text(json.dumps(cola, ensure_ascii=False, indent=2), encoding="utf-8")

def enviar_item(ruta: srt, carga: dict, cola: list[dict]) -> bool:
    url = f"{URL}{ruta}"
    try:
        r = requests.post(url, json=carga, timeout=10)
        r.raise_for_status()
        return True
    except Exception as exc:
        print(f"[Offline] Fallo en {ruta} ({exc}). Guardando en local.")
        cola.append({"ruta": ruta, "carga": carga})
        guardar_cola(cola)
        return False

def vaciar_cola(cola: list[dict]) -> None:
    if not cola:
        return
    pendientes = []
    for item in cola:
        try:
            r = requests.post(f"{URL}{item['ruta']}", json=item["carga"], timeout=10)
            r.raise_for_status()
            print(f"[Sincronizando] Enviando desde cola: {item['ruta']}")
        except Exception:
            pendientes.append(item)
    cola[:] = pendientes
    guardar_cola(cola)

def main() -> None:
    cola = cargar_cola()
    muestras_cpu = []
    muestras_ram = []
    ultimo_envio = time.monotonic()
    ultima_alerta = 0.0

    print(f"Agente Edge iniciado -> {URL}")
    # Calibración inicial (no bloquea CPU)
    psutil.cpu_percent(interval=None)

    while True:
        cpu = psutil.cpu_percent(interval=None)
        ram = psutil.virtual_memory().percent
        muestras_cpu.append(cpu)
        muestras_ram.append(ram)

        ahora = time.monotonic()

        # 1. Alerta en el borde si se supera el umbral
        if cpu >= UMBRAL_CPU and (ahora - ultima_alerta) >= COOLDOWN_ALERTA:
            alerta = {
                "tipo": "CPU_ALTA",
                "valor": round(cpu, 2),
                "mensaje": f"Pico de CPU en nodo Edge: {cpu:.1f}%",
            }
            print(f"[Alerta] {alerta['mensaje']}")
            if enviar_item("/alertas", alerta, cola):
                ultima_alerta = ahora

        # 2. Envío periódico de media (ahorra peticiones a la nube)
        if (ahora - ultimo_envio) >= INTERVALO_ENVIO and muestras_cpu:
            carga = {
                "porcentaje_cpu": round(sum(muestras_cpu) / len(muestras_cpu), 2),
                "porcentaje_ram": round(sum(muestras_ram) / len(muestras_ram), 2),
                "muestras": len(muestras_cpu),
            }
            print(f"[Metrica] Media {carga['muestras']} muestras -> CPU {carga['porcentaje_cpu']}% | RAM {carga['porcentaje_ram']}%")
            if enviar_item("/metricas", carga, cola):
                vaciar_cola(cola)

            muestras_cpu.clear()
            muestras_ram.clear()
            ultimo_envio = ahora

        time.sleep(INTERVALO_LOCAL)

if __name__ == "__main__":
    main()