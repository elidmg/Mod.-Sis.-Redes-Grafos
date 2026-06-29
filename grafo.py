"""
=============================================================================
ARCHIVO: grafo.py
RESUMEN: 
Este archivo constituye el "Motor del Grafo" (Fase 1 del proyecto). 
Implementa la clase base 'Grafo' encargada de toda la lógica matemática y 
las estructuras de datos nativas (sin usar librerías de terceros).

Cumple con la restricción de usar representaciones vistas en clase, 
implementando DOS estructuras simultáneas para optimizar y validar:
1. Lista de Adyacencias (optimizada para Dijkstra en grafos dispersos).
2. Matriz de Distancias/Adyacencias (optimizada para el precálculo global).

Contiene dos algoritmos principales de enrutamiento:
- Dijkstra: Calcula la ruta bajo demanda usando una cola de prioridad.
- Precálculo (Dantzig/Floyd-Warshall): Precalcula todas las rutas posibles 
  desde el inicio en O(V^3), almacenando tanto las distancias mínimas 
  como los nodos sucesores para poder reconstruir la ruta exacta en O(1).
=============================================================================
"""

import heapq

class Grafo:
    def __init__(self):
        # Nodos registrados en el grafo
        self.nodos = []
        
        # Representación 1: Lista de Adyacencia para Dijkstra
        self.adjacencias = {}
        
        # Representación 2: Matrices para el precálculo global
        self.matriz_distancias = {}
        self.matriz_siguientes = {} # Vital para reconstruir la ruta exacta del precálculo

    def agregar_nodo(self, nodo):
        """Registra un nuevo nodo (intersección) en las estructuras."""
        if nodo not in self.adjacencias:
            self.adjacencias[nodo] = []
            self.nodos.append(nodo)

    def agregar_arista(self, origen, destino, peso):
        """Agrega una conexión bidireccional (calle/carrera) entre dos nodos."""
        self.agregar_nodo(origen)
        self.agregar_nodo(destino)
        
        # Poblamos la lista de adyacencia
        self.adjacencias[origen].append((destino, peso))
        self.adjacencias[destino].append((origen, peso))

    # =========================================================================
    # ALGORITMO 1: MÉTODO EXPLÍCITO DE CONSULTA (DIJKSTRA)
    # =========================================================================
    def dijkstra(self, inicio, objetivo):
        """
        Algoritmo de Dijkstra adaptado para el proyecto.
        Retorna: (costo_minimo_total, [lista_con_la_ruta_exacta])
        """
        # Validación de seguridad
        if inicio not in self.adjacencias or objetivo not in self.adjacencias:
            return float('inf'), []

        # Cola de prioridad para explorar siempre el camino más barato primero
        cola = [(0, inicio)]
        
        # Diccionarios de rastreo
        costos = {nodo: float('inf') for nodo in self.adjacencias}
        costos[inicio] = 0
        padres = {inicio: None} # Para reconstruir la ruta hacia atrás

        while cola:
            costo_actual, nodo_actual = heapq.heappop(cola)

            # Si llegamos al destino, reconstruimos la ruta desde el diccionario 'padres'
            if nodo_actual == objetivo:
                ruta = []
                nodo_rastreo = objetivo
                while nodo_rastreo is not None:
                    ruta.append(nodo_rastreo)
                    nodo_rastreo = padres[nodo_rastreo]
                return costo_actual, ruta[::-1] # Invertimos para que vaya de Inicio -> Fin

            # Optimización: ignorar rutas más lentas que las ya encontradas
            if costo_actual > costos[nodo_actual]:
                continue

            # Exploración de vecinos
            for vecino, peso in self.adjacencias[nodo_actual]:
                nuevo_costo = costo_actual + peso
                
                # Si encontramos un atajo, lo registramos y lo metemos a la cola
                if nuevo_costo < costos[vecino]:
                    costos[vecino] = nuevo_costo
                    padres[vecino] = nodo_actual
                    heapq.heappush(cola, (nuevo_costo, vecino))

        return float('inf'), [] # Retorno de falla si no hay camino posible

    # =========================================================================
    # ALGORITMO 2: MÉTODO DE PRECÁLCULO GLOBAL (DANTZIG / FLOYD-WARSHALL)
    # =========================================================================
    def _inicializar_matrices(self):
        """Prepara las matrices de distancias y de rutas con valores iniciales."""
        for u in self.nodos:
            self.matriz_distancias[u] = {}
            self.matriz_siguientes[u] = {}
            for v in self.nodos:
                if u == v:
                    self.matriz_distancias[u][v] = 0
                    self.matriz_siguientes[u][v] = u
                else:
                    self.matriz_distancias[u][v] = float('inf')
                    self.matriz_siguientes[u][v] = None
                    
        # Cargar los pesos base directamente desde las aristas creadas
        for u in self.adjacencias:
            for v, peso in self.adjacencias[u]:
                self.matriz_distancias[u][v] = peso
                self.matriz_siguientes[u][v] = v

    def precalcular_todo(self):
        """
        Ejecuta el precálculo de todos los caminos mínimos posibles en el grafo.
        Llena las matrices para permitir consultas inmediatas posteriores.
        """
        self._inicializar_matrices()
        
        # Evaluamos si pasar por un nodo intermedio 'k' mejora la ruta entre 'i' y 'j'
        for k in self.nodos:
            for i in self.nodos:
                for j in self.nodos:
                    costo_alternativo = self.matriz_distancias[i][k] + self.matriz_distancias[k][j]
                    
                    if self.matriz_distancias[i][j] > costo_alternativo:
                        self.matriz_distancias[i][j] = costo_alternativo
                        # Actualizamos la matriz de seguimiento para guardar la ruta exacta
                        self.matriz_siguientes[i][j] = self.matriz_siguientes[i][k]

    def consultar_ruta_precalculada(self, inicio, objetivo):
        """
        Consulta las matrices precalculadas para extraer la información.
        Retorna: (costo_minimo_total, [lista_con_la_ruta_exacta])
        """
        # Si no hay ruta precalculada, retorna infinito
        if self.matriz_distancias.get(inicio, {}).get(objetivo, float('inf')) == float('inf'):
            return float('inf'), []
            
        # Reconstrucción de la ruta hacia adelante usando la matriz de siguientes
        ruta = [inicio]
        nodo_actual = inicio
        
        while nodo_actual != objetivo:
            nodo_actual = self.matriz_siguientes[nodo_actual][objetivo]
            ruta.append(nodo_actual)
            
        costo_total = self.matriz_distancias[inicio][objetivo]
        return costo_total, ruta