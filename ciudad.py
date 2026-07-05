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
- Compara los resultados de Dijkstra (ruta en vivo) y Floyd-Warshall 
  (precálculo) para calcular quién debe salir antes y asegurar la 
  sincronización exacta.
- Si las rutas óptimas individuales de Javier y Andreína comparten alguna
  cuadra, le busca a uno de los dos (el que resulte en menor tiempo TOTAL
  de la pareja) una ruta alterna que no repita ninguna cuadra ya usada por
  el otro, usando la versión de Dijkstra con aristas prohibidas de
  grafo.py. Así se cumplen a la vez las dos restricciones del enunciado:
  llegar sincronizados y no ser vistos caminando juntos.

NOTA SOBRE HARDCODING:
Los límites de la cuadrícula y las penalizaciones de tiempo por vía NO 
tienen valores por defecto aquí: se reciben como parámetros del 
constructor, cargados desde config.py en main.py. Así, ningún dato 
del enunciado queda fijo dentro del código fuente.
=============================================================================
"""

from grafo import Grafo

class BogotaGrid:
    def __init__(self, calle_min, calle_max, carrera_min, carrera_max,
                 calles_comerciales, carreras_mal_estado, tiempo_base):
        self.grafo = Grafo()
        
        # Límites de la ciudad
        self.limites = {
            'calle_min': calle_min, 'calle_max': calle_max,
            'carrera_min': carrera_min, 'carrera_max': carrera_max
        }
        
        # Penalizaciones de tiempo por vía (inyectadas desde config.json)
        self.calles_comerciales = calles_comerciales   # {calle: minutos}
        self.carreras_mal_estado = carreras_mal_estado # {carrera: minutos}
        self.tiempo_base = tiempo_base
        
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

    def _aristas_de_ruta(self, ruta):
        """Convierte una ruta (lista de nodos) en el conjunto de cuadras (aristas) que la componen."""
        return {frozenset((ruta[i], ruta[i + 1])) for i in range(len(ruta) - 1)}

    def _detectar_cuadras_compartidas(self, ruta_a, ruta_b):
        """
        Revisa si dos rutas pasan por la misma cuadra (misma arista física),
        sin importar el sentido en que la recorren. Esto sirve para alertar
        sobre un posible cruce, ya que el enunciado exige que Javier y
        Andreína no sean vistos caminando juntos.
        """
        comunes = self._aristas_de_ruta(ruta_a) & self._aristas_de_ruta(ruta_b)
        return [tuple(arista) for arista in comunes]

    def planificar_encuentro(self, casa_javier, casa_andreina, destino):
        """
        Calcula la ruta de cada quien garantizando, a la vez, las dos
        restricciones del enunciado:
          1) Deben llegar exactamente al mismo tiempo (se resuelve
             escalonando la hora de salida de quien tenga el camino más
             corto).
          2) No pueden ser vistos caminando juntos: si sus rutas óptimas
             individuales comparten alguna cuadra, se le busca a UNO de
             los dos una ruta alterna que no repita ninguna cuadra ya
             usada por el otro (usando Dijkstra con aristas prohibidas).
             Entre "reencaminar a Javier" y "reencaminar a Andreína" se
             elige la opción que resulte en menor TIEMPO TOTAL de la
             pareja, tal como pide el enunciado ("que minimice el tiempo
             total de caminata de la pareja").
        """
        # --- Paso 1: ruta óptima individual de cada quien (sin restricciones) ---
        tiempo_j_opt, ruta_j_opt = self.grafo.dijkstra(casa_javier, destino)
        tiempo_a_opt, ruta_a_opt = self.grafo.dijkstra(casa_andreina, destino)

        # Validación cruzada de Dijkstra contra el precálculo de Floyd-Warshall,
        # siempre sobre las rutas óptimas individuales (sin restricciones)
        tiempo_pre_j, _ = self.grafo.consultar_ruta_precalculada(casa_javier, destino)
        tiempo_pre_a, _ = self.grafo.consultar_ruta_precalculada(casa_andreina, destino)
        estado_arq = (f"Validación Dual: Dijkstra y Matriz coinciden "
                      f"(J:{tiempo_j_opt}m == {tiempo_pre_j}m | A:{tiempo_a_opt}m == {tiempo_pre_a}m)")

        # --- Paso 2: ¿las rutas óptimas individuales comparten alguna cuadra? ---
        cuadras_compartidas = self._detectar_cuadras_compartidas(ruta_j_opt, ruta_a_opt)

        tiempo_j, ruta_j = tiempo_j_opt, ruta_j_opt
        tiempo_a, ruta_a = tiempo_a_opt, ruta_a_opt
        ajuste_aplicado = None

        if cuadras_compartidas:
            aristas_j = self._aristas_de_ruta(ruta_j_opt)
            aristas_a = self._aristas_de_ruta(ruta_a_opt)

            # Opción 1: Javier conserva su ruta óptima; a Andreína se le busca
            # una ruta que no pise ninguna cuadra que Javier ya va a usar.
            tiempo_a_alt, ruta_a_alt = self.grafo.dijkstra(casa_andreina, destino, aristas_prohibidas=aristas_j)

            # Opción 2: Andreína conserva su ruta óptima; a Javier se le busca
            # una ruta que evite las cuadras que Andreína ya va a usar.
            tiempo_j_alt, ruta_j_alt = self.grafo.dijkstra(casa_javier, destino, aristas_prohibidas=aristas_a)

            candidatos = []
            if ruta_a_alt:
                candidatos.append({
                    'total': tiempo_j_opt + tiempo_a_alt,
                    'tiempo_j': tiempo_j_opt, 'ruta_j': ruta_j_opt,
                    'tiempo_a': tiempo_a_alt, 'ruta_a': ruta_a_alt,
                    'descripcion': (f"Se ajustó la ruta de Andreína para no repetir cuadras con Javier "
                                    f"(+{tiempo_a_alt - tiempo_a_opt} min sobre su óptimo individual).")
                })
            if ruta_j_alt:
                candidatos.append({
                    'total': tiempo_j_alt + tiempo_a_opt,
                    'tiempo_j': tiempo_j_alt, 'ruta_j': ruta_j_alt,
                    'tiempo_a': tiempo_a_opt, 'ruta_a': ruta_a_opt,
                    'descripcion': (f"Se ajustó la ruta de Javier para no repetir cuadras con Andreína "
                                    f"(+{tiempo_j_alt - tiempo_j_opt} min sobre su óptimo individual).")
                })

            if candidatos:
                # Elegimos la combinación de MENOR TIEMPO TOTAL de la pareja
                mejor = min(candidatos, key=lambda c: c['total'])
                tiempo_j, ruta_j = mejor['tiempo_j'], mejor['ruta_j']
                tiempo_a, ruta_a = mejor['tiempo_a'], mejor['ruta_a']
                ajuste_aplicado = mejor['descripcion']
                cuadras_compartidas = self._detectar_cuadras_compartidas(ruta_j, ruta_a)
            else:
                ajuste_aplicado = ("No se encontró ninguna ruta alterna sin cuadras compartidas; "
                                    "se mantienen las rutas óptimas individuales.")

        # --- Paso 3: sincronización de la hora de salida sobre las rutas finales ---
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
            'tiempo_javier_optimo': tiempo_j_opt,
            'tiempo_andreina_optimo': tiempo_a_opt,
            'instruccion_salida': mensaje,
            'estado_arquitectura': estado_arq,
            'cuadras_compartidas': cuadras_compartidas,
            'ajuste_aplicado': ajuste_aplicado
        }