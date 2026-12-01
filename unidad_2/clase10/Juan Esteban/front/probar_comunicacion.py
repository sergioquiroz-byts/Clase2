from controladores.comunicacion import Comunicacion, ErrorComunicacion

comunicacion = Comunicacion()
datos = {
    'fecha': '2026-11-03',
    'texto': 'Carta de prueba para la clase de comunicación.',
    'remitente': 'Juan Esteban',
    'destinatario': 'Mamá',
    'direccion': 'Calle 10 # 5-20, Caicedonia',
}

try:
    creada = comunicacion.crear('cartas', datos)
    id = creada['id']
    print('POST   creada con id', id)

    print('GET    hay', len(comunicacion.listar('cartas')), 'cartas')
    print('GET    consultada de:', comunicacion.consultar('cartas', id)['remitente'])

    datos['destinatario'] = 'Papá'
    print('PUT    destinatario:', comunicacion.reemplazar('cartas', id, datos)['destinatario'])

    cambio = {'texto': 'Texto cambiado solo con PATCH.'}
    print('PATCH  texto:', comunicacion.modificar('cartas', id, cambio)['texto'])

    comunicacion.eliminar('cartas', id)
    print('DELETE eliminada')
except ErrorComunicacion as error:
    print('Algo falló:', error)

try:
    comunicacion.consultar('cartas', 999999)
except ErrorComunicacion as error:
    print('Código', error.codigo, '->', error)

try:
    datos['remitente'] = 'Al'
    comunicacion.crear('cartas', datos)
except ErrorComunicacion as error:
    print('Código', error.codigo, '->', error)
