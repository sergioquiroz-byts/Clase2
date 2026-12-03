import itertools
from pathlib import Path
import threading

from servidor_clima import CIUDADES, ServidorCaido, consultar_clima

RUTA_LOG = Path("registro_clima.txt")
INTERVALO_MONITOR = 10

lock_salida = threading.Lock()
lock_contadores = threading.Lock()
evento_detener = threading.Event()

lecturas_ok = 0
fallas_total = 0


def registrar_evento(origen: str, mensaje: str, es_falla: bool = False) -> None:
    global lecturas_ok, fallas_total

    with lock_contadores:
        if es_falla:
            fallas_total += 1
        else:
            lecturas_ok += 1

    linea = f"[{origen}] {mensaje}"
    with lock_salida:
        print(linea)
        with RUTA_LOG.open("a", encoding="utf-8") as archivo:
            archivo.write(linea + "\n")
            archivo.flush()


def consultar_ciudad(ciudad: str, origen: str) -> None:
    try:
        datos = consultar_clima(ciudad)
    except ServidorCaido as error:
        registrar_evento(origen, f"FALLA: {error}", es_falla=True)
        return

    texto = (
        f"{datos['hora']} {datos['ciudad']}: "
        f"{datos['temperatura']} °C, {datos['humedad']} %"
    )
    registrar_evento(origen, texto, es_falla=False)


def bucle_monitor() -> None:
    ciclo_ciudades = itertools.cycle(CIUDADES)
    for ciudad in ciclo_ciudades:
        if evento_detener.is_set():
            break
        consultar_ciudad(ciudad, "monitor")
        if evento_detener.wait(timeout=INTERVALO_MONITOR):
            break

    with lock_salida:
        print("[monitor] Hilo detenido.")


def main() -> None:
    ciudades_texto = ", ".join(CIUDADES)
    print(f"Estación del clima. Ciudades: {ciudades_texto}")
    print('Escriba una ciudad para consultarla ya, "estado" para ver los contadores o "salir".')

    hilo_monitor = threading.Thread(target=bucle_monitor, name="MonitorClima")
    hilo_monitor.start()

    while True:
        try:
            entrada = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            entrada = "salir"

        if not entrada:
            continue

        comando_lower = entrada.lower()

        if comando_lower == "salir":
            evento_detener.set()
            hilo_monitor.join()
            with lock_salida:
                print("Programa terminado.")
            break

        if comando_lower == "estado":
            with lock_contadores:
                actual_ok = lecturas_ok
                actual_fallas = fallas_total
            with lock_salida:
                print(f"Lecturas: {actual_ok} · Fallas: {actual_fallas}")
            continue

        ciudad_match = next(
            (c for c in CIUDADES if c.lower() == comando_lower),
            None,
        )

        if ciudad_match:
            with lock_salida:
                print(f"[manual] Consultando {ciudad_match}…")
            threading.Thread(
                target=consultar_ciudad,
                args=(ciudad_match, "manual"),
                daemon=True,
            ).start()
        else:
            with lock_salida:
                print("Comando no reconocido.")


if __name__ == "__main__":
    main()