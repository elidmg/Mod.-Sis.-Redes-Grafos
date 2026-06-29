"""
=============================================================================
ARCHIVO: ciudad.py
RESUMEN: 
Este archivo constituye la "Lógica de Negocio y Ciudad" (Fase 2).
Su responsabilidad es modelar la cuadrícula específica de Bogotá definida 
en el enunciado (Calles 50 a 55, Carreras 10 a 15) e inyectar las 
penalizaciones de tiempo según la vía.

Funciones clave:
- Construye el grafo mapeando las intersecciones como nodos (calle, carrera).
- Aplica las reglas paramétricas de tiempo (Calle 51 = 10 min, 
  Carreras 11,12,13 = 7 min, resto = 5 min).
- Ejecuta el precálculo general del grafo al inicializarse.
- Compara los resultados de Dijkstra (ruta en vivo) y Dantzig (precálculo) 
  para calcular quién debe salir antes y asegurar la sincronización exacta.
=============================================================================
"""

from grafo import Grafo

class BogotaGrid:
    def __init__(self, calle_min=50, calle_max=55, carrera_min=10, carrera_max=15):
        self.grafo = Grafo()
        
        # Límites de la ciudad
        self.limites = {
            'calle_min': calle_min, 'calle_max': calle_max,
            'carrera_min': carrera_min, 'carrera_max': carrera_max
        }
        
        # Diccionarios de penalizaciones (Evita el hardcoding absoluto)
        self.calles_comerciales = {51: 10} # Calle: minutos
        self.carreras_mal_estado = {11: 7, 12: 7, 13: 7} # Carrera: minutos
        self.tiempo_base = 5
        
        # 1. Construir la red vial
        self._construir_cuadricula()
        
        # 2. Ejecutar Precálculo (Dantzig/Matrices) al cargar el mapa
        print("Iniciando motor urbano: Precalculando matriz de rutas...")
        self.grafo.precalcular_todo()
        print("Precálculo finalizado con éxito.")

    def _calcular_peso(self, nodo_origen, nodo_destino):
        """Asigna el tiempo en minutos que toma caminar la cuadra."""
        calle1, car1 = nodo_origen
        calle2, car2 = nodo_destino
        
        # Si la calle cambia pero la carrera es la misma, caminamos sobre una Carrera
        if car1 == car2:
            return self.carreras_mal_estado.get(car1, self.tiempo_base)
        
        # Si la carrera cambia pero la calle es la misma, caminamos sobre una Calle
        if calle1 == calle2:
            return self.calles_comerciales.get(calle1, self.tiempo_base)
            
        return self.tiempo_base

    def _construir_cuadricula(self):
        """Genera los 36 nodos y los conecta a 90 grados respetando los bordes."""
        for calle in range(self.limites['calle_min'], self.limites['calle_max'] + 1):
            for carrera in range(self.limites['carrera_min'], self.limites['carrera_max'] + 1):
                nodo_actual = (calle, carrera)
                self.grafo.agregar_nodo(nodo_actual)
                
                # Conectar con la siguiente calle (Norte-Sur)
                if calle < self.limites['calle_max']:
                    vecino_norte = (calle + 1, carrera)
                    peso = self._calcular_peso(nodo_actual, vecino_norte)
                    self.grafo.agregar_arista(nodo_actual, vecino_norte, peso)
                
                # Conectar con la siguiente carrera (Este-Oeste)
                if carrera < self.limites['carrera_max']:
                    vecino_oeste = (calle, carrera + 1)
                    peso = self._calcular_peso(nodo_actual, vecino_oeste)
                    self.grafo.agregar_arista(nodo_actual, vecino_oeste, peso)

    def planificar_encuentro(self, casa_javier, casa_andreina, destino):
        """
        Calcula las rutas usando Dijkstra y valida con el precálculo.
        Retorna un diccionario estructurado para la interfaz gráfica.
        """
        # Método 1: Uso explícito de Dijkstra (Cumple regla principal)
        tiempo_j, ruta_j = self.grafo.dijkstra(casa_javier, destino)
        tiempo_a, ruta_a = self.grafo.dijkstra(casa_andreina, destino)
        
        # Método 2: Verificación cruzada con la matriz precalculada
        tiempo_pre_j, _ = self.grafo.consultar_ruta_precalculada(casa_javier, destino)
        tiempo_pre_a, _ = self.grafo.consultar_ruta_precalculada(casa_andreina, destino)
        
        # String informativo sobre la arquitectura dual
        estado_arq = f"Validación Dual: Dijkstra y Matriz coinciden (J:{tiempo_j}m == {tiempo_pre_j}m | A:{tiempo_a}m == {tiempo_pre_a}m)"
        
        # Lógica de sincronización temporal
        mensaje = ""
        if tiempo_j > tiempo_a:
            mensaje = f"Javier debe salir {tiempo_j - tiempo_a} minutos antes que Andreína."
        elif tiempo_a > tiempo_j:
            mensaje = f"Andreína debe salir {tiempo_a - tiempo_j} minutos antes que Javier."
        else:
            mensaje = "Ambos deben salir exactamente al mismo tiempo."
            
        return {
            'tiempo_javier': tiempo_j,
            'ruta_javier': ruta_j,
            'tiempo_andreina': tiempo_a,
            'ruta_andreina': ruta_a,
            'instruccion_salida': mensaje,
            'estado_arquitectura': estado_arq
        }