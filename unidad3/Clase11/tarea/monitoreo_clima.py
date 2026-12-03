from datetime import datetime
from pathlib import Path
import time

from servidor_clima import CIUDADES, ServidorCaido, consultar_clima

RUTA_LOG = Path("registro_clima.txt")
MAX_REINTENTOS = 3
ESPERA_REINTENTO = 1.0


def consultar_con_reintento(ciudad: str) -> dict | None:
    for intento in range(1, MAX_REINTENTOS + 1):
        try:
            return consultar_clima(ciudad)
        except ServidorCaido as error:
            print(f"[AVISO] {error} (intento {intento}/{MAX_REINTENTOS})")
            if intento < MAX_REINTENTOS:
                time.sleep(ESPERA_REINTENTO)
    return None


def formatear_lectura(datos: dict) -> str:
    return (
        f"[{datos['hora']}] {datos['ciudad']:<10} | "
        f"Temp: {datos['temperatura']} °C | Humedad: {datos['humedad']}%"
    )


def ejecutar_ronda(archivo) -> None:
    for ciudad in CIUDADES:
        datos = consultar_con_reintento(ciudad)
        if datos:
            linea = formatear_lectura(datos)
            print(linea)
            archivo.write(linea + "\n")
        else:
            mensaje = (
                f"[{datetime.now().strftime('%H:%M:%S')}] {ciudad:<10} | "
                f"SIN RESPUESTA tras {MAX_REINTENTOS} intentos"
            )
            print(mensaje)
            archivo.write(mensaje + "\n")
        archivo.flush()


def main() -> None:
    print("Iniciando monitoreo climático (Ctrl+C para detener)...")
    with RUTA_LOG.open("a", encoding="utf-8") as archivo:
        try:
            while True:
                ejecutar_ronda(archivo)
                time.sleep(2)
        except KeyboardInterrupt:
            print("\nMonitoreo detenido por el usuario.")

if __name__ == "__main__":
    main()