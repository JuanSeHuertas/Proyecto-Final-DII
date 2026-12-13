# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: app.py
# Propósito: punto de entrada de la aplicación de escritorio en Flet para el
# proyecto "Optimizador de Rutas — Dijkstra & IA Local" (arquitectura MVC).

# Propósito: configurar la ventana de escritorio en modo claro Material Design 3
# e inicializar el controlador principal MVC de la aplicación.
# Parámetros:
#   page: instancia de ft.Page suministrada por Flet.
# Resultado esperado: None (monta y renderiza la aplicación en pantalla).
def main(page):
    import flet as ft
    from src.ui.controllers.main_controller import MainController
    from src.ui.theme import (
        ALTO_VENTANA_INICIAL,
        ALTO_VENTANA_MINIMO,
        ANCHO_VENTANA_INICIAL,
        ANCHO_VENTANA_MINIMO,
        COLOR_FONDO,
        TemaAcademico,
    )

    page.title = "Optimizador de Rutas — Dijkstra & IA Local"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = TemaAcademico.crear_tema_flet()
    page.bgcolor = COLOR_FONDO
    page.padding = 0
    page.spacing = 0

    page.window.width = ANCHO_VENTANA_INICIAL
    page.window.height = ALTO_VENTANA_INICIAL
    page.window.min_width = ANCHO_VENTANA_MINIMO
    page.window.min_height = ALTO_VENTANA_MINIMO

    controlador = MainController(page)
    controlador.iniciar()


if __name__ == "__main__":
    import sys

    if sys.version_info < (3, 10):
        mensaje = "Se necesita Python 3.10 o superior: https://www.python.org/downloads/"
        try:
            import tkinter as tk
            from tkinter import messagebox
            ventana = tk.Tk()
            ventana.withdraw()
            messagebox.showerror("Requisitos del programa", mensaje, parent=ventana)
            ventana.destroy()
        except Exception:
            print(mensaje, file=sys.stderr)
        sys.exit(1)

    from src.verificar_requisitos import preparar_entorno

    if preparar_entorno():
        import flet as ft
        ft.run(main)
