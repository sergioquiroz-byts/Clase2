import re
from datetime import datetime


class Validaciones():

    @staticmethod
    def validarTexto(valor, campo, minimo, maximo):
        texto = valor.strip()
        if not texto:
            return campo + ': falta este dato.'
        if len(texto) < minimo:
            return campo + ': debe tener al menos ' + str(minimo) + ' caracteres.'
        if len(texto) > maximo:
            return campo + ': admite máximo ' + str(maximo) + ' caracteres.'
        return None

    @staticmethod
    def validarNombre(valor, campo, minimo):
        if not re.fullmatch('[A-Za-zÁÉÍÓÚáéíóúÑñ ]{' + str(minimo) + ',}', valor.strip()):
            return campo + ': solo letras, mínimo ' + str(minimo) + ' caracteres.'
        return None

    @staticmethod
    def validarFecha(valor, campo):
        try:
            datetime.strptime(valor.strip(), '%Y-%m-%d')
        except ValueError:
            return campo + ': use el formato AAAA-MM-DD.'
        return None

    @staticmethod
    def validarCarta(carta):
        errores = [
            Validaciones.validarFecha(carta.fecha.get(), 'Fecha'),
            Validaciones.validarNombre(carta.remitente.get(), 'Remitente', 3),
            Validaciones.validarTexto(carta.destinatario.get(), 'Destinatario', 1, 100),
            Validaciones.validarTexto(carta.direccion.get(), 'Dirección', 5, 200),
            Validaciones.validarTexto(carta.texto.get(), 'Texto', 5, 1000),
        ]
        return [error for error in errores if error]
