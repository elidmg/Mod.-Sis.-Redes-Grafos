from ciudad import BogotaGrid
from config import GRID, PESOS, PERSONAJES, DESTINOS_INICIALES
import networkx as nx
import matplotlib.pyplot as plt


# =============================================================================
# CONSTRUCCIÓN DEL ESTADO INICIAL (a partir de config.py, cero hardcoding aquí)
# =============================================================================
def construir_ciudad():
    return BogotaGrid(
        calle_min=GRID['calle_min'],
        calle_max=GRID['calle_max'],
        carrera_min=GRID['carrera_min'],
        carrera_max=GRID['carrera_max'],
        calles_comerciales=PESOS['calles_comerciales'],
        carreras_mal_estado=PESOS['carreras_mal_estado'],
        tiempo_base=PESOS['tiempo_base']
    )


def construir_destinos_iniciales():
    return {nombre: (v['calle'], v['carrera']) for nombre, v in DESTINOS_INICIALES.items()}


# =============================================================================
# UTILIDADES DE ENTRADA POR CONSOLA
# =============================================================================
def pedir_entero(mensaje):
    """Pide un entero por consola hasta que el usuario ingrese uno válido."""
    while True:
        valor = input(mensaje).strip()
        try:
            return int(valor)
        except ValueError:
            print("  > Ingrese un número entero válido.")


# =============================================================================
# MENÚ E INTERACCIÓN
# =============================================================================
def mostrar_menu(destinos):
    print("\n" + "=" * 58)
    print("   SISTEMA DE ENRUTAMIENTO URBANO - ENCUENTRO CLANDESTINO")
    print("=" * 58)
    nombres = list(destinos.keys())
    for i, nombre in enumerate(nombres, start=1):
        calle, carrera = destinos[nombre]
        print(f"  {i}. {nombre}  (Calle {calle}, Carrera {carrera})")
    print("  A. Agregar nuevo establecimiento")
    print("  M. Renderizar mapa de la última ruta calculada")
    print("  S. Salir")
    return nombres


def agregar_destino(destinos, limites):
    nombre = input("Nombre del nuevo establecimiento: ").strip()
    if not nombre:
        print("  > El nombre no puede estar vacío.")
        return

    calle = pedir_entero(f"Calle ({limites['calle_min']}-{limites['calle_max']}): ")
    carrera = pedir_entero(f"Carrera ({limites['carrera_min']}-{limites['carrera_max']}): ")

    if not (limites['calle_min'] <= calle <= limites['calle_max']) or \
       not (limites['carrera_min'] <= carrera <= limites['carrera_max']):
        print(f"  > Fuera de límites. Calle: {limites['calle_min']}-{limites['calle_max']}, "
              f"Carrera: {limites['carrera_min']}-{limites['carrera_max']}.")
        return

    destinos[nombre] = (calle, carrera)
    print(f"  > '{nombre}' añadido a la cuadrícula de Bogotá.")


def calcular_y_mostrar(ciudad, casa_javier, casa_andreina, nombre_destino, destino_coords):
    """Calcula las rutas con Dijkstra/Floyd-Warshall y muestra el resultado por consola."""
    res = ciudad.planificar_encuentro(casa_javier, casa_andreina, destino_coords)

    print(f"\n=== PLANIFICACIÓN PARA: {nombre_destino.upper()} ===")
    print(f">> {res['estado_arquitectura']}\n")

    if res['ajuste_aplicado']:
        print(f"⚙ AJUSTE ANTI-CRUCE: {res['ajuste_aplicado']}\n")

    print(f"[JAVIER - {casa_javier}]")
    print(f"  Tiempo de ruta : {res['tiempo_javier']} minutos")
    print(f"  Trayectoria    : {res['ruta_javier']}\n")

    print(f"[ANDREÍNA - {casa_andreina}]")
    print(f"  Tiempo de ruta : {res['tiempo_andreina']} minutos")
    print(f"  Trayectoria    : {res['ruta_andreina']}\n")

    print("=" * 58)
    print(f"INSTRUCCIÓN CRÍTICA: {res['instruccion_salida'].upper()}")
    print("=" * 58)

    cuadras = res['cuadras_compartidas']
    if cuadras:
        print(f"\n⚠ ALERTA DE CRUCE: ambas rutas comparten {len(cuadras)} cuadra(s):")
        for a, b in cuadras:
            print(f"    {a} <-> {b}")
        print("  No fue posible evitarlo con una ruta alterna; verifiquen manualmente.")
    else:
        print("\n✓ Las rutas no comparten ninguna cuadra: no hay riesgo de cruce.")

    return res


# =============================================================================
# VISUALIZACIÓN (única sección que usa librerías externas: solo para dibujar)
# =============================================================================
def dibujar_mapa(limites, casa_javier, casa_andreina, destino_coords, resultado):
    G = nx.Graph()

    # Mapear los nodos de la ciudad en coordenadas físicas para el plot
    for calle in range(limites['calle_min'], limites['calle_max'] + 1):
        for car in range(limites['carrera_min'], limites['carrera_max'] + 1):
            nodo = (calle, car)
            # Carrera es el eje X (se invierte más abajo porque crece de este
            # a oeste) y Calle es el eje Y (crece de sur a norte).
            G.add_node(nodo, pos=(car, calle))

            if calle < limites['calle_max']:
                G.add_edge(nodo, (calle + 1, car))
            if car < limites['carrera_max']:
                G.add_edge(nodo, (calle, car + 1))

    pos = nx.get_node_attributes(G, 'pos')
    titulo = (f"Cuadrícula Bogotá (Cll {limites['calle_min']}-{limites['calle_max']} / "
              f"Kr {limites['carrera_min']}-{limites['carrera_max']})")
    plt.figure("Visualizador de Rutas Urbanas", figsize=(10, 7))
    plt.title(titulo, fontsize=14, fontweight="bold")

    # Dibujar base de la ciudad
    nx.draw(G, pos, node_color='#cccccc', node_size=200, edge_color='#dddddd', with_labels=True, font_size=7)

    # La numeración de carreras crece de este a oeste (según el enunciado);
    # invertimos el eje X para que la orientación visual sea la correcta.
    plt.gca().invert_xaxis()

    # Procesar y dibujar rutas
    ruta_j = resultado['ruta_javier']
    aristas_j = [(ruta_j[i], ruta_j[i + 1]) for i in range(len(ruta_j) - 1)]
    nx.draw_networkx_edges(G, pos, edgelist=aristas_j, edge_color='#00bcd4', width=3, label='Ruta Javier')

    ruta_a = resultado['ruta_andreina']
    aristas_a = [(ruta_a[i], ruta_a[i + 1]) for i in range(len(ruta_a) - 1)]
    nx.draw_networkx_edges(G, pos, edgelist=aristas_a, edge_color='#e91e63', width=3, label='Ruta Andreína')

    # Resaltar puntos clave
    nx.draw_networkx_nodes(G, pos, nodelist=[casa_javier], node_color='#00bcd4', node_size=500, label="Origen Javier")
    nx.draw_networkx_nodes(G, pos, nodelist=[casa_andreina], node_color='#e91e63', node_size=500, label="Origen Andreína")
    nx.draw_networkx_nodes(G, pos, nodelist=[destino_coords], node_color='#ffc107', node_size=700,
                            node_shape='D', label="Punto de Encuentro")

    plt.legend(loc="upper left", bbox_to_anchor=(1, 1))
    plt.subplots_adjust(right=0.75)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.show()


# =============================================================================
# PROGRAMA PRINCIPAL
# =============================================================================
def main():
    ciudad = construir_ciudad()
    limites = GRID
    casa_javier = (PERSONAJES['javier']['calle'], PERSONAJES['javier']['carrera'])
    casa_andreina = (PERSONAJES['andreina']['calle'], PERSONAJES['andreina']['carrera'])
    destinos = construir_destinos_iniciales()

    ultimo_resultado = None
    ultimo_destino_coords = None

    while True:
        nombres = mostrar_menu(destinos)
        opcion = input("\nSeleccione una opción: ").strip().upper()

        if opcion == 'S':
            print("Hasta luego.")
            break

        elif opcion == 'A':
            agregar_destino(destinos, limites)

        elif opcion == 'M':
            if ultimo_resultado is None:
                print("  > Primero calcule una ruta (seleccione un destino del menú).")
            else:
                dibujar_mapa(limites, casa_javier, casa_andreina, ultimo_destino_coords, ultimo_resultado)

        else:
            try:
                idx = int(opcion) - 1
            except ValueError:
                idx = -1

            if 0 <= idx < len(nombres):
                nombre_sel = nombres[idx]
                ultimo_destino_coords = destinos[nombre_sel]
                ultimo_resultado = calcular_y_mostrar(
                    ciudad, casa_javier, casa_andreina, nombre_sel, ultimo_destino_coords
                )
            else:
                print("  > Opción inválida, intente de nuevo.")


if __name__ == "__main__":
    main()