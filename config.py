# Límites de la cuadrícula de Bogotá (Calle 50-55, Carrera 10-15)
GRID = {
    'calle_min': 50,
    'calle_max': 55,
    'carrera_min': 10,
    'carrera_max': 15
}

# Penalizaciones de tiempo (minutos) por tipo de vía
PESOS = {
    'calles_comerciales': {51: 10},              # Calle: minutos por cuadra
    'carreras_mal_estado': {11: 7, 12: 7, 13: 7}, # Carrera: minutos por cuadra
    'tiempo_base': 5                              # Resto de las vías
}

# Domicilios de Javier y Andreína
PERSONAJES = {
    'javier':   {'calle': 54, 'carrera': 14},
    'andreina': {'calle': 52, 'carrera': 13}
}

# Establecimientos nocturnos iniciales (se pueden agregar más en vivo desde el menú)
DESTINOS_INICIALES = {
    'Discoteca The Darkness': {'calle': 50, 'carrera': 14},
    'Bar La Pasión':          {'calle': 54, 'carrera': 11},
    'Cervecería Mi Rolita':   {'calle': 50, 'carrera': 12}
}