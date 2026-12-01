import tkinter as tk
from tkinter import messagebox, ttk

from tkcalendar import DateEntry

from controladores.comunicacion import Comunicacion, ErrorComunicacion
from controladores.validaciones import Validaciones
from modelos.carta import Carta

ROJO = '#b00020'


class Interfaz():

    def __init__(self):
        self.ventana_principal = tk.Tk()
        self.carta = Carta(self.ventana_principal)
        self.comunicacion = Comunicacion()
        self.labels_error = []
        self.text_texto = None

    def leer_texto(self):
        # El cuadro de texto no tiene variable propia: se copia al modelo.
        texto = self.text_texto.get('1.0', 'end-1c')
        self.carta.texto.set(texto)
        return texto

    def al_cambiar(self, validacion, label_error):
        label_error.config(text=validacion() or '')

    def accion_guardar(self):
        self.leer_texto()
        errores = Validaciones.validarCarta(self.carta)
        if errores:
            messagebox.showwarning('Revise los datos', '\n'.join(errores))
            return

        try:
            creada = self.comunicacion.crear('cartas', self.carta.a_diccionario())
        except ErrorComunicacion as error:
            messagebox.showerror('No se pudo guardar', str(error))
            return

        messagebox.showinfo(
            'Guardado',
            'Carta de ' + creada['remitente'] + ' para ' + creada['destinatario'] +
            ' guardada con el id ' + str(creada['id']) + '.'
        )
        self.accion_limpiar()

    def accion_limpiar(self):
        self.carta.limpiar()
        self.text_texto.delete('1.0', 'end')
        for label_error in self.labels_error:
            label_error.config(text='')

    def al_cerrar(self):
        if messagebox.askyesno('Salir', '¿Seguro que quieres cerrar la aplicación?'):
            self.ventana_principal.destroy()

    def crear_campo(self, texto, widget, validacion=None, eventos=()):
        label = tk.Label(self.ventana_principal, text=texto)
        label.pack(anchor='w')
        widget.pack(anchor='w')
        if validacion is None:
            return
        label_error = tk.Label(self.ventana_principal, text='', fg=ROJO)
        label_error.pack(anchor='w')
        for evento in eventos:
            widget.bind(evento, lambda e: self.al_cambiar(validacion, label_error))
        self.labels_error.append(label_error)

    def mostrar_interfaz(self):
        carta = self.carta
        self.ventana_principal.title('Carta')
        self.ventana_principal.geometry('380x620')
        self.ventana_principal.configure(padx=16, pady=12)

        entry_fecha = DateEntry(self.ventana_principal,
                                textvariable=carta.fecha,
                                date_pattern='dd/mm/yyyy')
        entry_remitente = tk.Entry(self.ventana_principal,
                                   textvariable=carta.remitente, width=35)
        combo_destinatario = ttk.Combobox(self.ventana_principal,
                                          textvariable=carta.destinatario,
                                          values=['Mamá', 'Papá', 'Hermano', 'Amigo', 'Profesor'],
                                          state='readonly')
        entry_direccion = tk.Entry(self.ventana_principal,
                                   textvariable=carta.direccion, width=35)
        self.text_texto = tk.Text(self.ventana_principal, height=5, width=30)

        self.crear_campo(
            'Fecha', entry_fecha,
            lambda: Validaciones.validarFecha(carta.fecha.get(), 'Fecha'),
            ('<<DateEntrySelected>>', '<KeyRelease>'),
        )
        self.crear_campo(
            'Remitente', entry_remitente,
            lambda: Validaciones.validarNombre(carta.remitente.get(), 'Remitente', 3),
            ('<KeyRelease>',),
        )
        self.crear_campo('Destinatario', combo_destinatario)
        self.crear_campo(
            'Dirección', entry_direccion,
            lambda: Validaciones.validarTexto(carta.direccion.get(), 'Dirección', 5, 200),
            ('<KeyRelease>',),
        )
        self.crear_campo(
            'Texto', self.text_texto,
            lambda: Validaciones.validarTexto(self.leer_texto(), 'Texto', 5, 1000),
            ('<KeyRelease>',),
        )

        boton_guardar = tk.Button(self.ventana_principal, text='Guardar', command=self.accion_guardar)
        boton_limpiar = tk.Button(self.ventana_principal, text='Limpiar', command=self.accion_limpiar)
        boton_guardar.pack(side='left', pady=10)
        boton_limpiar.pack(side='left', padx=8, pady=10)

        self.ventana_principal.protocol('WM_DELETE_WINDOW', self.al_cerrar)
        self.ventana_principal.mainloop()
