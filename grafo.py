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
- Dijkstra: Calcula la ruta bajo demanda usando una cola de prioridad hecha
  a mano (sin librerías externas: se busca manualmente el nodo pendiente
  de menor costo en cada iteración). Admite un conjunto opcional de
  ARISTAS PROHIBIDAS: esta es la adaptación de Dijkstra que exige el
  enunciado para poder buscarle a una persona una ruta que no repita
  ninguna cuadra ya utilizada por la otra (restricción de "no ser vistos
  caminando juntos").
- Precálculo (Floyd-Warshall): Precalcula los caminos mínimos entre TODOS 
  los pares de nodos en O(V^3), almacenando tanto las distancias mínimas 
  como los nodos sucesores para poder reconstruir la ruta exacta en O(1).
  NOTA: este es el algoritmo de Floyd-Warshall. No debe confundirse con
  el algoritmo de Dantzig, que es una técnica distinta (también vista en
  clase) para el mismo problema de caminos mínimos entre todos los pares.
=============================================================================
"""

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
    def dijkstra(self, inicio, objetivo, aristas_prohibidas=None):
        """
        Algoritmo de Dijkstra adaptado para el proyecto.
        Retorna: (costo_minimo_total, [lista_con_la_ruta_exacta])

        La cola de prioridad se implementa a mano con una lista: en cada
        iteración se recorre la lista de nodos pendientes y se extrae el
        de menor costo acumulado (equivalente a "pop" de una cola de
        prioridad, pero sin usar ninguna librería externa). Para el tamaño
        de grafo de este proyecto (cuadrícula urbana) el costo extra de la
        búsqueda lineal es insignificante.

        aristas_prohibidas: conjunto opcional de frozenset({nodoA, nodoB})
        que el algoritmo debe tratar como si no existieran. Es la
        ADAPTACIÓN de Dijkstra a la restricción de que Javier y Andreína no
        pueden ser vistos caminando juntos: al buscarle una ruta alterna a
        una de las dos personas, se le prohíben las cuadras que ya va a
        usar la otra.
        """
        if aristas_prohibidas is None:
            aristas_prohibidas = set()

        # Validación de seguridad
        if inicio not in self.adjacencias or objetivo not in self.adjacencias:
            return float('inf'), []

        # Diccionarios de rastreo
        costos = {nodo: float('inf') for nodo in self.adjacencias}
        costos[inicio] = 0
        padres = {inicio: None}  # Para reconstruir la ruta hacia atrás
        visitados = set()

        # Cola de prioridad manual: lista de (nodo, costo) pendientes de procesar
        pendientes = [(inicio, 0)]

        while pendientes:
            # Buscar manualmente el pendiente con menor costo (extracción del mínimo)
            idx_min = 0
            for i in range(1, len(pendientes)):
                if pendientes[i][1] < pendientes[idx_min][1]:
                    idx_min = i
            nodo_actual, costo_actual = pendientes.pop(idx_min)

            # Si ya fue procesado con un costo mejor, lo ignoramos
            if nodo_actual in visitados:
                continue
            visitados.add(nodo_actual)

            # Si llegamos al destino, reconstruimos la ruta desde el diccionario 'padres'
            if nodo_actual == objetivo:
                ruta = []
                nodo_rastreo = objetivo
                while nodo_rastreo is not None:
                    ruta.append(nodo_rastreo)
                    nodo_rastreo = padres[nodo_rastreo]
                return costo_actual, ruta[::-1]  # Invertimos para que vaya de Inicio -> Fin

            # Exploración de vecinos
            for vecino, peso in self.adjacencias[nodo_actual]:
                if vecino in visitados:
                    continue
                # No se puede pisar una cuadra ya reservada por la otra persona
                if frozenset((nodo_actual, vecino)) in aristas_prohibidas:
                    continue
                nuevo_costo = costo_actual + peso

                # Si encontramos un atajo, lo registramos y lo agregamos a los pendientes
                if nuevo_costo < costos[vecino]:
                    costos[vecino] = nuevo_costo
                    padres[vecino] = nodo_actual
                    pendientes.append((vecino, nuevo_costo))

        return float('inf'), []  # Retorno de falla si no hay camino posible

    # =========================================================================
    # ALGORITMO 2: MÉTODO DE PRECÁLCULO GLOBAL (FLOYD-WARSHALL)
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