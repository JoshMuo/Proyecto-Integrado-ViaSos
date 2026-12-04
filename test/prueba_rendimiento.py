import time
import statistics
from selenium import webdriver
from selenium.webdriver.edge.options import Options

edge_options = Options()
# edge_options.add_argument("--headless")  # Quita el '#' si no quieres ver la ventana abrirse

driver = webdriver.Edge(options=edge_options)

URL_OBJETIVO = "http://127.0.0.1:8000/"  # Cambia esto a la URL que deseas probar
ITERACIONES = 10

tiempos_totales = []
tiempos_servidor = []

print(f"Iniciando prueba de rendimiento en {URL_OBJETIVO} ({ITERACIONES} iteraciones)...\n")

try:
    for i in range(1, ITERACIONES + 1):
        inicio = time.perf_counter()
        driver.get(URL_OBJETIVO)
        fin = time.perf_counter()

        # Obtener métricas reales de navegación del navegador (primer elemento de la lista)
        nav_timing = driver.execute_script(
            "return window.performance.getEntriesByType('navigation');"
        )
        
        tiempo_servidor_ms = nav_timing[0]['responseEnd'] - nav_timing[0]['requestStart']
        tiempo_carga_total_ms = (fin - inicio) * 1000

        tiempos_servidor.append(tiempo_servidor_ms)
        tiempos_totales.append(tiempo_carga_total_ms)

        print(f"Iteración {i:02d} -> Servidor: {tiempo_servidor_ms:.2f} ms | Carga total: {tiempo_carga_total_ms:.2f} ms")

    print("\n--- RESUMEN DE RENDIMIENTO ---")
    print(f"Promedio respuesta servidor : {statistics.mean(tiempos_servidor):.2f} ms")
    print(f"Promedio carga total página : {statistics.mean(tiempos_totales):.2f} ms")
    print(f"Tiempo mínimo registrado    : {min(tiempos_totales):.2f} ms")
    print(f"Tiempo máximo registrado    : {max(tiempos_totales):.2f} ms")

finally:
    driver.quit()


