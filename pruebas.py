import time
from main import construir_tabla_hash, buscar_hashing


def sacar_frecuencia(item):
    return item[1]


def buscar_normal(lista, prefijo):
    inicio = time.perf_counter()
    encontradas = []

    for palabra, frecuencia in lista:
        if palabra.startswith(prefijo):
            encontradas.append((palabra, frecuencia))

    encontradas.sort(key=sacar_frecuencia, reverse=True)
    fin = time.perf_counter()

    tiempo = (fin - inicio) * 1000
    return encontradas[:5], tiempo


cantidades = [303, 10000, 50000]

for total in cantidades:
    lista_prueba = []

    for numero in range(total):
        if numero % 2 == 0:
            lista_prueba.append(("silla" + str(numero), numero))
        else:
            lista_prueba.append(("programa" + str(numero), numero))

    inicio_carga = time.perf_counter()
    tabla = construir_tabla_hash(lista_prueba)
    fin_carga = time.perf_counter()
    tiempo_carga = (fin_carga - inicio_carga) * 1000

    sugerencias_hash, tiempo_hash = buscar_hashing(tabla, "silla")
    sugerencias_normal, tiempo_normal = buscar_normal(lista_prueba, "silla")

    print("Cantidad de palabras:", total)
    print("  Tiempo en cargar la tabla:", round(tiempo_carga, 2), "ms")
    print("  Tiempo buscando con Hashing:", round(tiempo_hash, 5), "ms")
    print("  Tiempo buscando en lista:", round(tiempo_normal, 5), "ms")
    print()