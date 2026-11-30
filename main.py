import difflib
import os
import time
import tkinter as tk

def sacar_frecuencia(item):
    return item[1]

def quitar_tildes(texto):
    texto = texto.replace("á", "a")
    texto = texto.replace("é", "e")
    texto = texto.replace("í", "i")
    texto = texto.replace("ó", "o")
    texto = texto.replace("ú", "u")
    return texto

def cargar_diccionario(ruta_archivo):
    lista_palabras = []

    if not os.path.exists(ruta_archivo):
        return lista_palabras

    with open(ruta_archivo, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            linea = linea.strip()
            if not linea or "," not in linea:
                continue
            partes = linea.split(",")
            palabra = partes[0].strip().lower()
            try:
                frecuencia = int(partes[1].strip())
            except ValueError:
                continue
            if palabra:
                lista_palabras.append((palabra, frecuencia))
    return lista_palabras

def construir_tabla_hash(lista_palabras, limite=5):
    ordenadas = sorted(lista_palabras, key=sacar_frecuencia, reverse=True)
    tabla_prefijos = {}

    for palabra, frecuencia in ordenadas:
        palabra_limpia = quitar_tildes(palabra)
        for i in range(1, len(palabra_limpia) + 1):
            prefijo = palabra_limpia[:i]
            if prefijo not in tabla_prefijos:
                tabla_prefijos[prefijo] = []
            if len(tabla_prefijos[prefijo]) < limite:
                tabla_prefijos[prefijo].append((palabra, frecuencia))

    return tabla_prefijos


def buscar_hashing(tabla_prefijos, texto_usuario):
    prefijo = quitar_tildes(texto_usuario.strip().lower())
    inicio = time.perf_counter()
    resultados = tabla_prefijos.get(prefijo, [])
    tiempo_ms = (time.perf_counter() - inicio) * 1000
    return resultados, tiempo_ms


def abrir_bloc():
    carpeta = os.path.dirname(os.path.abspath(__file__))
    ruta = os.path.join(carpeta, "diccionario.txt")

    inicio_carga = time.perf_counter()
    lista_palabras = cargar_diccionario(ruta)
    tabla_prefijos = construir_tabla_hash(lista_palabras)
    tiempo_carga = (time.perf_counter() - inicio_carga) * 1000

    # corregir tildes y errores
    ordenadas = sorted(lista_palabras, key=sacar_frecuencia, reverse=True)
    palabras_exactas = set()
    mapa_sin_tilde = {}
    lista_sin_tilde = []

    for palabra, frec in ordenadas:
        palabras_exactas.add(palabra)
        limpia = quitar_tildes(palabra)
        if limpia not in mapa_sin_tilde:
            mapa_sin_tilde[limpia] = palabra
            lista_sin_tilde.append(limpia)
    ventana = tk.Tk()
    ventana.title("Autocompletado de Palabras")
    ventana.geometry("680x420")
    ventana.configure(bg="#1e1e1e")

    sugerencias = []
    pos_inicio = ["1.0"]
    pos_fin = ["1.0"]
    if lista_palabras:
        info_carga = (
            f"Archivo: diccionario.txt | {len(lista_palabras)} palabras "
            f"({tiempo_carga:.2f} ms) | Orden: mayor frecuencia"
        )
    else:
        info_carga = "Error: no se encontro diccionario.txt"

    barra_estado = tk.Label(
        ventana,
        text=info_carga,
        anchor="w",
        bg="#181818",
        fg="#a6a6a6",
        font=("Consolas", 9),
        padx=10,
        pady=5,
    )
    barra_estado.pack(side="bottom", fill="x")
    barra_sugerencias = tk.Frame(ventana, bg="#252526", height=44, padx=8, pady=6)
    barra_sugerencias.pack(side="bottom", fill="x")
    barra_sugerencias.pack_propagate(False)
    caja_texto = tk.Text(
        ventana,
        font=("Consolas", 12),
        bg="#1e1e1e",
        fg="#e6e6e6",
        insertbackground="#ffffff",
        selectbackground="#264f78",
        relief="flat",
        padx=14,
        pady=12,
        wrap="word",
        undo=True,
    )
    caja_texto.pack(side="top", fill="both", expand=True)
    caja_texto.focus()

    def limpiar_barra(mensaje="Escribe para ver sugerencias..."):
        for elemento in barra_sugerencias.winfo_children():
            elemento.destroy()
        sugerencias.clear()

        tk.Label(
            barra_sugerencias,
            text=mensaje,
            bg="#252526",
            fg="#888888",
            font=("Consolas", 10),
        ).pack(side="left", padx=4)

    def poner_palabra(palabra_elegida):
        inicio = caja_texto.index(pos_inicio[0])
        fin = caja_texto.index(pos_fin[0])

        caja_texto.delete(inicio, fin)
        caja_texto.insert(inicio, palabra_elegida + " ")
        caja_texto.mark_set(tk.INSERT, f"{inicio} + {len(palabra_elegida) + 1}c")

        limpiar_barra()
        barra_estado.config(
            text=f"Completado: {palabra_elegida} | Orden: mayor frecuencia"
        )
        caja_texto.focus()

    def mostrar_sugerencias(lista_opciones, es_correccion=False):
        for elemento in barra_sugerencias.winfo_children():
            elemento.destroy()
        sugerencias.clear()

        if es_correccion:
            fondo = "#4d2222"
            texto_color = "#ffb3b3"
            fondo_activo = "#732d2d"
        else:
            fondo = "#333333"
            texto_color = "#ffffff"
            fondo_activo = "#007acc"

        for palabra in lista_opciones:
            sugerencias.append(palabra)

            def crear_clic(pal=palabra):
                def al_clic():
                    poner_palabra(pal)
                return al_clic

            boton = tk.Button(
                barra_sugerencias,
                text=palabra,
                font=("Consolas", 10),
                bg=fondo,
                fg=texto_color,
                activebackground=fondo_activo,
                activeforeground="#ffffff",
                relief="flat",
                padx=10,
                pady=2,
                cursor="hand2",
                command=crear_clic(),
            )
            boton.pack(side="left", padx=4)

    def obtener_palabra_actual():
        texto_antes = caja_texto.get("1.0", tk.INSERT)
        if not texto_antes or texto_antes[-1].isspace():
            return "", None, None

        fin = len(texto_antes)
        inicio = fin
        while inicio > 0 and not texto_antes[inicio - 1].isspace():
            inicio -= 1

        palabra = texto_antes[inicio:fin].lower()
        indice_fin = caja_texto.index(tk.INSERT)
        indice_inicio = caja_texto.index(f"{indice_fin} - {len(palabra)}c")
        return palabra, indice_inicio, indice_fin

    def buscar_parecidas(palabra):
        limpia = quitar_tildes(palabra)
        if len(limpia) < 3:
            return []

        coincidencias = difflib.get_close_matches(
            limpia, lista_sin_tilde, n=5, cutoff=0.72
        )
        resultado = []
        for candidata in coincidencias:
            if abs(len(limpia) - len(candidata)) <= 2:
                resultado.append(mapa_sin_tilde[candidata])
        return resultado

    def corregir_palabra(palabra):
        if palabra in palabras_exactas:
            return None
        limpia = quitar_tildes(palabra)
        if limpia in mapa_sin_tilde:
            return mapa_sin_tilde[limpia]
        parecidas = buscar_parecidas(palabra)
        if parecidas:
            return parecidas[0]

        return None

    def al_dar_espacio(event):
        palabra, inicio, fin = obtener_palabra_actual()
        if not palabra:
            return

        correccion = corregir_palabra(palabra)
        if correccion:
            caja_texto.delete(inicio, fin)
            caja_texto.insert(inicio, correccion + " ")
            caja_texto.mark_set(tk.INSERT, f"{inicio} + {len(correccion) + 1}c")
            limpiar_barra()
            barra_estado.config(
                text=f"Corregido automaticamente: '{palabra}' -> '{correccion}'"
            )
            return "break"

    def al_escribir(event=None):
        if event is not None:
            if event.keysym == "space":
                limpiar_barra()
                return
            if event.keysym in (
                    "Shift_L", "Shift_R", "Control_L", "Control_R", "Caps_Lock", "Tab"
            ):
                return

        palabra, inicio, fin = obtener_palabra_actual()
        if not palabra:
            limpiar_barra()
            return

        pos_inicio[0] = inicio
        pos_fin[0] = fin

        # Busqueda principal de hhashing de prefijos (los 5 mas usados por frecuencia)
        resultados, tiempo_ms = buscar_hashing(tabla_prefijos, palabra)

        if resultados:
            solo_palabras = []
            for pal, frec in resultados:
                solo_palabras.append(pal)
            mostrar_sugerencias(solo_palabras, es_correccion=False)
            barra_estado.config(
                text=f"Top {len(resultados)} por frecuencia | Hashing: {tiempo_ms:.4f} ms (Clic o Tab)"
            )
            return
        parecidas = buscar_parecidas(palabra)
        if parecidas:
            mostrar_sugerencias(parecidas, es_correccion=True)
            barra_estado.config(
                text=f"Posible error en '{palabra}' | Toca abajo o presiona Espacio para corregir"
            )
            return

        limpiar_barra(f"Sin sugerencias para '{palabra}'")
        barra_estado.config(
            text=f"Sin coincidencias para '{palabra}' | Hashing: {tiempo_ms:.4f} ms"
        )

    def al_dar_tab(event=None):
        if sugerencias:
            poner_palabra(sugerencias[0])
            return "break"

    limpiar_barra()
    caja_texto.bind("<space>", al_dar_espacio)
    caja_texto.bind("<KeyRelease>", al_escribir)
    caja_texto.bind("<Tab>", al_dar_tab)

    ventana.mainloop()


if __name__ == "__main__":
    abrir_bloc()