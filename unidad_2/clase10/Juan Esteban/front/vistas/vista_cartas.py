import tkinter as tk
from tkinter import ttk

from controladores.validaciones import Validaciones
from modelos.carta import Carta
from vistas.vista_base import VistaBase


class VistaCartas(VistaBase):

    titulo_formulario = 'Datos de la carta'
    recurso = 'cartas'
    columnas = (
        ('id', 'Id', 40),
        ('fecha', 'Fecha', 90),
        ('remitente', 'Remitente', 130),
        ('destinatario', 'Destinatario', 110),
        ('direccion', 'Dirección', 170),
        ('texto', 'Texto', 260),
    )

    def crear_modelo(self):
        return Carta(self)

    def crear_campos(self, marco):
        entry_fecha = ttk.Entry(marco, textvariable=self.modelo.fecha)
        entry_remitente = ttk.Entry(marco, textvariable=self.modelo.remitente)
        combo_destinatario = ttk.Combobox(
            marco, textvariable=self.modelo.destinatario,
            values=Carta.DESTINATARIOS, state='readonly'
        )
        entry_direccion = ttk.Entry(marco, textvariable=self.modelo.direccion)

        self.agregar_campo(marco, 0, 0, 'Fecha (AAAA-MM-DD)', entry_fecha)
        self.agregar_campo(marco, 0, 2, 'Remitente', entry_remitente)
        self.agregar_campo(marco, 1, 0, 'Destinatario', combo_destinatario)
        self.agregar_campo(marco, 1, 2, 'Dirección', entry_direccion)

        # El texto es largo: va en un cuadro de varias líneas, que no tiene
        # variable propia. Se copia desde y hacia el modelo.
        etiqueta = ttk.Label(marco, text='Texto')
        self.cuadro_texto = tk.Text(marco, height=4, width=40)
        etiqueta.grid(row=2, column=0, sticky='nw', padx=(0, 6), pady=4)
        self.cuadro_texto.grid(row=2, column=1, columnspan=3, sticky='ew', pady=4)

    def actualizar_botones(self):
        super().actualizar_botones()
        # Se llama cada vez que el modelo cambia (seleccionar, limpiar, consultar).
        self.cuadro_texto.delete('1.0', 'end')
        self.cuadro_texto.insert('1.0', self.modelo.texto.get())

    def leer_cuadro_texto(self):
        self.modelo.texto.set(self.cuadro_texto.get('1.0', 'end-1c'))

    def validar(self):
        self.leer_cuadro_texto()
        return Validaciones.validarCarta(self.modelo)

    def datos_formulario(self):
        self.leer_cuadro_texto()
        return self.modelo.a_diccionario()

    def valores_fila(self, registro):
        texto = ' '.join(registro['texto'].split())
        if len(texto) > 40:
            texto = texto[:37] + '...'
        return (
            registro['id'],
            registro['fecha'],
            registro['remitente'],
            registro['destinatario'],
            registro['direccion'],
            texto,
        )

    def texto_confirmar_eliminar(self, registro):
        return ('¿Eliminar la carta de ' + registro['remitente'] +
                ' para ' + registro['destinatario'] + '?')
