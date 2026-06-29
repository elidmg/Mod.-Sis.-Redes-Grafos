"""
=============================================================================
ARCHIVO: main.py
RESUMEN: 
Este archivo constituye la "Interfaz Gráfica y Visualización" (Fase 3).
Es el punto de entrada (ejecutable) del programa.

Cumple con:
- Cero hardcoding: Permite agregar nuevos sitios de encuentro en tiempo real.
- Uso de Librerías de Terceros exclusivo para dibujado: Emplea NetworkX 
  y Matplotlib únicamente para renderizar el grafo y las rutas generadas.
- Estética Urbana: Uso de Tkinter con una paleta oscura, elegante y moderna,
  facilitando la interacción de los profesores durante la defensa oral.
=============================================================================
"""

import tkinter as tk
from tkinter import ttk, messagebox
from ciudad import BogotaGrid
import networkx as nx
import matplotlib.pyplot as plt

# Paleta de Colores (Estética Dark/Urbana)
BG_COLOR = "#121212"      # Fondo Oscuro
PANEL_COLOR = "#1e1e1e"   # Paneles
TEXT_COLOR = "#e0e0e0"    # Texto Claro
ACCENT_BLUE = "#00bcd4"   # Cian Neón (Javier)
ACCENT_PINK = "#e91e63"   # Rosa Neón (Andreína)
SUCCESS_GREEN = "#4caf50" # Verde Confirmación

class AppEncuentro:
    def __init__(self, root):
        self.root = root
        self.root.title("Encuentro Clandestino Bogotá")
        self.root.geometry("650x750")
        self.root.configure(bg=BG_COLOR)
        
        # Inicializar Lógica de Negocio
        self.ciudad = BogotaGrid()
        self.casa_javier = (54, 14)
        self.casa_andreina = (52, 13)
        
        # Destinos iniciales base (Diccionario Dinámico)
        self.destinos = {
            "Discoteca The Darkness": (50, 14),
            "Bar La Pasión": (54, 11),
            "Cervecería Mi Rolita": (50, 12)
        }
        self.resultado_actual = None
        self.destino_actual = None

        self._construir_ui()

    def _construir_ui(self):
        # --- Título ---
        tk.Label(self.root, text="SISTEMA DE ENRUTAMIENTO URBANO", bg=BG_COLOR, fg=ACCENT_BLUE, font=("Helvetica", 16, "bold")).pack(pady=15)

        # --- Panel de Selección de Destinos ---
        frm_sel = tk.Frame(self.root, bg=PANEL_COLOR, padx=15, pady=15)
        frm_sel.pack(fill="x", padx=20, pady=5)
        
        tk.Label(frm_sel, text="Destino a visitar:", bg=PANEL_COLOR, fg=TEXT_COLOR, font=("Helvetica", 11)).grid(row=0, column=0, sticky="w")
        
        self.combo_dest = ttk.Combobox(frm_sel, values=list(self.destinos.keys()), state="readonly", width=30)
        self.combo_dest.grid(row=0, column=1, padx=10)
        if self.destinos: self.combo_dest.current(0)
        
        btn_calc = tk.Button(frm_sel, text="Calcular Tiempos", bg=ACCENT_BLUE, fg="black", font=("Helvetica", 10, "bold"), command=self.calcular_rutas)
        btn_calc.grid(row=0, column=2, padx=10)

        # --- Panel Dinámico (Cero Hardcoding) ---
        frm_nuevo = tk.LabelFrame(self.root, text=" Agregar Nuevo Establecimiento (Defensa en Vivo) ", bg=PANEL_COLOR, fg=TEXT_COLOR, font=("Helvetica", 9))
        frm_nuevo.pack(fill="x", padx=20, pady=15, ipadx=10, ipady=10)
        
        tk.Label(frm_nuevo, text="Nombre:", bg=PANEL_COLOR, fg=TEXT_COLOR).grid(row=0, column=0, padx=5)
        self.ent_nombre = tk.Entry(frm_nuevo, width=18)
        self.ent_nombre.grid(row=0, column=1, padx=5)
        
        tk.Label(frm_nuevo, text="Calle (50-55):", bg=PANEL_COLOR, fg=TEXT_COLOR).grid(row=0, column=2, padx=5)
        self.ent_calle = tk.Entry(frm_nuevo, width=5)
        self.ent_calle.grid(row=0, column=3, padx=5)
        
        tk.Label(frm_nuevo, text="Carrera (10-15):", bg=PANEL_COLOR, fg=TEXT_COLOR).grid(row=0, column=4, padx=5)
        self.ent_carrera = tk.Entry(frm_nuevo, width=5)
        self.ent_carrera.grid(row=0, column=5, padx=5)
        
        btn_add = tk.Button(frm_nuevo, text="Añadir", bg=SUCCESS_GREEN, fg="white", command=self.agregar_destino)
        btn_add.grid(row=0, column=6, padx=10)

        # --- Panel de Resultados (Terminal Style) ---
        self.txt_out = tk.Text(self.root, height=14, bg="#000000", fg="#00ff00", font=("Consolas", 10), padx=10, pady=10)
        self.txt_out.pack(fill="both", expand=True, padx=20, pady=5)
        self.txt_out.insert(tk.END, "Esperando parámetros...\n")

        # --- Botón Visualización Grafo ---
        btn_plot = tk.Button(self.root, text="RENDERIZAR MAPA Y TRAYECTORIAS", bg=ACCENT_PINK, fg="white", font=("Helvetica", 12, "bold"), command=self.dibujar_mapa)
        btn_plot.pack(pady=15, fill="x", padx=20)

    def agregar_destino(self):
        nombre = self.ent_nombre.get().strip()
        try:
            calle = int(self.ent_calle.get())
            carrera = int(self.ent_carrera.get())
            
            if not nombre:
                messagebox.showwarning("Aviso", "El nombre no puede estar vacío.")
                return
            if not (50 <= calle <= 55) or not (10 <= carrera <= 15):
                messagebox.showwarning("Límites", "Calle: 50 a 55. Carrera: 10 a 15.")
                return
                
            self.destinos[nombre] = (calle, carrera)
            self.combo_dest['values'] = list(self.destinos.keys())
            self.combo_dest.set(nombre)
            
            self.ent_nombre.delete(0, tk.END)
            self.ent_calle.delete(0, tk.END)
            self.ent_carrera.delete(0, tk.END)
            
            messagebox.showinfo("Éxito", f"'{nombre}' añadido a la cuadrícula de Bogotá.")
            
        except ValueError:
            messagebox.showerror("Error", "Ingrese valores numéricos enteros para Calle y Carrera.")

    def calcular_rutas(self):
        seleccion = self.combo_dest.get()
        if not seleccion: return
        
        self.destino_actual = self.destinos[seleccion]
        self.resultado_actual = self.ciudad.planificar_encuentro(self.casa_javier, self.casa_andreina, self.destino_actual)
        
        res = self.resultado_actual
        out = f"=== PLANIFICACIÓN PARA: {seleccion.upper()} ===\n"
        out += f">> {res['estado_arquitectura']}\n\n"
        
        out += f"[JAVIER - {self.casa_javier}]\n"
        out += f"  > Tiempo de ruta : {res['tiempo_javier']} minutos\n"
        out += f"  > Trayectoria    : {res['ruta_javier']}\n\n"
        
        out += f"[ANDREÍNA - {self.casa_andreina}]\n"
        out += f"  > Tiempo de ruta : {res['tiempo_andreina']} minutos\n"
        out += f"  > Trayectoria    : {res['ruta_andreina']}\n\n"
        
        out += "========================================================\n"
        out += f"INSTRUCCIÓN CRÍTICA: {res['instruccion_salida'].upper()}\n"
        out += "========================================================\n"
        
        self.txt_out.delete(1.0, tk.END)
        self.txt_out.insert(tk.END, out)

    def dibujar_mapa(self):
        if not self.resultado_actual:
            messagebox.showwarning("Atención", "Calcule las rutas primero.")
            return

        G = nx.Graph()
        
        # Mapear los nodos de la ciudad en coordenadas físicas para el plot
        for calle in range(50, 56):
            for car in range(10, 16):
                nodo = (calle, car)
                # En un plano cartesiano, Carrera es el eje X (Oeste-Este) 
                # y Calle es el eje Y (Sur-Norte)
                G.add_node(nodo, pos=(car, calle)) 
                
                # Recrear aristas visuales
                if calle < 55: G.add_edge(nodo, (calle+1, car))
                if car < 15: G.add_edge(nodo, (calle, car+1))

        pos = nx.get_node_attributes(G, 'pos')
        plt.figure("Visualizador de Rutas Urbanas", figsize=(10, 7))
        plt.title("Cuadrícula Bogotá (Cll 50-55 / Kr 10-15)", fontsize=14, fontweight="bold")
        
        # Dibujar base de la ciudad
        nx.draw(G, pos, node_color='#cccccc', node_size=200, edge_color='#dddddd', with_labels=True, font_size=7)
        
        # Procesar y dibujar rutas
        ruta_j = self.resultado_actual['ruta_javier']
        aristas_j = [(ruta_j[i], ruta_j[i+1]) for i in range(len(ruta_j)-1)]
        nx.draw_networkx_edges(G, pos, edgelist=aristas_j, edge_color='#00bcd4', width=3, label='Ruta Javier')
        
        ruta_a = self.resultado_actual['ruta_andreina']
        aristas_a = [(ruta_a[i], ruta_a[i+1]) for i in range(len(ruta_a)-1)]
        nx.draw_networkx_edges(G, pos, edgelist=aristas_a, edge_color='#e91e63', width=3, label='Ruta Andreína')
        
        # Resaltar puntos clave
        nx.draw_networkx_nodes(G, pos, nodelist=[self.casa_javier], node_color='#00bcd4', node_size=500, label="Origen Javier")
        nx.draw_networkx_nodes(G, pos, nodelist=[self.casa_andreina], node_color='#e91e63', node_size=500, label="Origen Andreína")
        nx.draw_networkx_nodes(G, pos, nodelist=[self.destino_actual], node_color='#ffc107', node_size=700, node_shape='D', label="Punto de Encuentro")

        # Leyenda y mostrar
        plt.legend(loc="upper left", bbox_to_anchor=(1, 1))
        plt.subplots_adjust(right=0.75) # Espacio para la leyenda
        plt.grid(True, linestyle='--', alpha=0.5)
        plt.show()

if __name__ == "__main__":
    root = tk.Tk()
    app = AppEncuentro(root)
    root.mainloop()