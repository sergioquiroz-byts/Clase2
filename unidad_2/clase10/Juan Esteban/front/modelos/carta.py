import tkinter as tk


class Carta():

    DESTINATARIOS = ('Mamá', 'Papá', 'Hermano', 'Amigo', 'Profesor')

    def __init__(self, ventana_principal):
        self.id = None
        self.fecha = tk.StringVar(ventana_principal)
        self.texto = tk.StringVar(ventana_principal)
        self.remitente = tk.StringVar(ventana_principal)
        self.destinatario = tk.StringVar(ventana_principal)
        self.direccion = tk.StringVar(ventana_principal)

    def cargar(self, datos):
        self.id = datos['id']
        self.fecha.set(datos['fecha'])
        self.texto.set(datos['texto'])
        self.remitente.set(datos['remitente'])
        self.destinatario.set(datos['destinatario'])
        self.direccion.set(datos['direccion'])

    def limpiar(self):
        self.id = None
        self.fecha.set('')
        self.texto.set('')
        self.remitente.set('')
        self.destinatario.set('')
        self.direccion.set('')

    def a_diccionario(self):
        return {
            'fecha': self.fecha.get().strip(),
            'texto': self.texto.get().strip(),
            'remitente': self.remitente.get().strip(),
            'destinatario': self.destinatario.get().strip(),
            'direccion': self.direccion.get().strip(),
        }
