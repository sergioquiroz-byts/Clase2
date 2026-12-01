import csv
import threading
from datetime import datetime
from pathlib import Path

from servidor_clima import CIUDADES, ServidorCaido, consultar_clima

INTERVALO_SEGUNDOS = 10

CARPETA_LECTURAS = Path(__file__).resolve().parent / 'lecturas'
COLUMNAS = ['hora', 'ciudad', 'temperatura', 'humedad', 'origen']

# Un solo candado protege el CSV y los dos contadores.
candado = threading.Lock()
lecturas = 0
fallas = 0


def archivo_de_hoy():
    return CARPETA_LECTURAS / ('lecturas_' + datetime.now().strftime('%Y%m%d') + '.csv')


def registrar_lectura(lectura, origen):
    """Agrega la lectura al CSV y suma al contador, todo dentro del candado."""
    global lecturas
    with candado:
        CARPETA_LECTURAS.mkdir(exist_ok=True)
        ruta = archivo_de_hoy()
        es_nuevo = not ruta.exists()
        with open(ruta, 'a', newline='', encoding='utf-8') as archivo:
            escritor = csv.writer(archivo)
            if es_nuevo:
                escritor.writerow(COLUMNAS)
            escritor.writerow([
                lectura['hora'], lectura['ciudad'], lectura['temperatura'],
                lectura['humedad'], origen,
            ])
        lecturas += 1


def registrar_falla():
    global fallas
    with candado:
        fallas += 1


def texto_lectura(lectura):
    return (lectura['hora'] + ' ' + lectura['ciudad'] + ': ' +
            str(lectura['temperatura']) + ' °C, ' + str(lectura['humedad']) + ' %')


def consultar_y_registrar(ciudad, origen, prefijo):
    """La consulta (lenta) va FUERA del candado; solo el registro va dentro."""
    try:
        lectura = consultar_clima(ciudad)
    except ServidorCaido as error:
        registrar_falla()
        print(prefijo + ' FALLA: ' + str(error))
        return False
    registrar_lectura(lectura, origen)
    print(prefijo + ' ' + texto_lectura(lectura))
    return True


class HiloMonitor(threading.Thread):

    def __init__(self):
        super().__init__(name='hilo_monitor', daemon=True)
        self.evento_parar = threading.Event()
        self.posicion = 0

    def run(self):
        while not self.evento_parar.is_set():
            ciudad = CIUDADES[self.posicion % len(CIUDADES)]
            self.posicion += 1
            consultar_y_registrar(ciudad, 'automática', '[monitor]')
            self.evento_parar.wait(INTERVALO_SEGUNDOS)
        print('[monitor] Hilo detenido.')

    def detener(self):
        self.evento_parar.set()


def consulta_manual(ciudad):
    hilo = threading.Thread(
        name='manual_' + ciudad, target=consultar_y_registrar,
        args=(ciudad, 'manual', '[manual]'), daemon=True,
    )
    hilo.start()


def buscar_ciudad(texto):
    for ciudad in CIUDADES:
        if ciudad.lower() == texto.lower():
            return ciudad
    return None


def main():
    print('Estación del clima. Ciudades: ' + ', '.join(CIUDADES))
    print('Escriba una ciudad para consultarla ya, "estado" para ver los '
          'contadores o "salir".')

    monitor = HiloMonitor()
    monitor.start()

    while True:
        try:
            comando = input('> ').strip()
        except (EOFError, KeyboardInterrupt):
            comando = 'salir'

        ciudad = buscar_ciudad(comando)
        if comando.lower() == 'salir':
            break
        elif comando.lower() == 'estado':
            with candado:
                print('Lecturas: ' + str(lecturas) + ' · Fallas: ' + str(fallas))
        elif ciudad:
            print('[manual] Consultando ' + ciudad + '…')
            consulta_manual(ciudad)
        else:
            print('Comando no reconocido.')

    monitor.detener()
    monitor.join(timeout=2)
    print('Programa terminado.')


if __name__ == '__main__':
    main()
