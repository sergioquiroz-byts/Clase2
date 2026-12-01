import tkinter as tk
from datetime import datetime


class Carta():

    def __init__(self, ventana_principal):
        self.fecha = tk.StringVar(ventana_principal)
        self.texto = tk.StringVar(ventana_principal)
        self.remitente = tk.StringVar(ventana_principal)
        self.destinatario = tk.StringVar(ventana_principal)
        self.direccion = tk.StringVar(ventana_principal)

    def limpiar(self):
        # La fecha vuelve a hoy porque el selector de fecha no admite vacío.
        self.fecha.set(datetime.now().strftime('%d/%m/%Y'))
        self.texto.set('')
        self.remitente.set('')
        self.destinatario.set('')
        self.direccion.set('')

    def a_diccionario(self):
        # La interfaz muestra dd/mm/aaaa; el servidor espera AAAA-MM-DD.
        fecha = datetime.strptime(self.fecha.get().strip(), '%d/%m/%Y')
        return {
            'fecha': fecha.strftime('%Y-%m-%d'),
            'texto': self.texto.get().strip(),
            'remitente': self.remitente.get().strip(),
            'destinatario': self.destinatario.get().strip(),
            'direccion': self.direccion.get().strip(),
        }
