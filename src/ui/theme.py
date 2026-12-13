# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/ui/theme.py
# Propósito: definir la paleta minimalista académica, las dimensiones base y
# los constructores reutilizables de estilos para Material Design 3 en Flet.

import flet as ft

# Paleta de colores académica minimalista.
COLOR_FONDO = "#F8F9FA"
COLOR_TARJETA = "#FFFFFF"
COLOR_BORDE = "#E2E8F0"
COLOR_PRIMARIO = "#1E293B"
COLOR_TEXTO_PRINCIPAL = "#0F172A"
COLOR_TEXTO_SECUNDARIO = "#64748B"

# Colores semánticos de ruta óptima, error y estado válido.
COLOR_RUTA_OPTIMA = "#DC2626"
COLOR_ERROR = "#DC2626"
COLOR_FONDO_ERROR = "#FEF2F2"
COLOR_BORDE_ERROR = "#FECACA"

COLOR_VALIDO = "#16A34A"
COLOR_FONDO_VALIDO = "#ECFDF5"
COLOR_BORDE_VALIDO = "#BBF7D0"

COLOR_SUPERFICIE_SUAVE = "#F1F5F9"

# Dimensiones base de la ventana y la estructura principal.
ANCHO_VENTANA_INICIAL = 1280
ALTO_VENTANA_INICIAL = 780
ANCHO_VENTANA_MINIMO = 1024
ALTO_VENTANA_MINIMO = 680
ANCHO_NAVIGATION_RAIL = 100
ALTO_APPBAR = 56
RADIO_TARJETA = 12
RADIO_PASTILLA = 999


# Propósito: mostrar una notificación SnackBar con color semántico de éxito o error.
# Parámetros:
#   page: instancia de ft.Page donde se mostrará la alerta.
#   mensaje: texto de la notificación.
#   es_error: True para fondo rojo de error, False para fondo verde de confirmación.
#   duracion: tiempo visible en milisegundos (por defecto 3500).
# Resultado esperado: None.
def mostrar_alerta(page, mensaje, es_error=False, duracion=3500):
    if es_error:
        color_fondo = COLOR_ERROR
    else:
        color_fondo = COLOR_VALIDO
    barra = ft.SnackBar(
        content=ft.Text(value=mensaje, color=COLOR_TARJETA, size=13),
        bgcolor=color_fondo,
        duration=duracion,
    )
    page.show_dialog(barra)


class TemaAcademico:
    """Agrupa la configuración visual y fábricas de contenedores en Flet."""

    # Propósito: construir el tema claro Material Design 3 de la aplicación.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Theme configurada con la paleta académica.
    @staticmethod
    def crear_tema_flet():
        esquema = ft.ColorScheme(
            primary=COLOR_PRIMARIO,
            on_primary=COLOR_TARJETA,
            surface=COLOR_TARJETA,
            on_surface=COLOR_TEXTO_PRINCIPAL,
            error=COLOR_ERROR,
            on_error=COLOR_TARJETA,
            outline=COLOR_BORDE,
        )
        return ft.Theme(
            use_material3=True,
            color_scheme_seed=COLOR_PRIMARIO,
            color_scheme=esquema,
        )

    # Propósito: crear una tarjeta blanca con borde sutil de 1px según la paleta.
    # Parámetros:
    #   contenido: control de Flet que irá dentro de la tarjeta.
    #   relleno: espacio interno en píxeles (por defecto 20).
    #   expandir: booleano que indica si la tarjeta ocupa todo el espacio disponible.
    # Resultado esperado: instancia de ft.Container estilizada como tarjeta.
    @staticmethod
    def crear_tarjeta(contenido, relleno=20, expandir=False):
        return ft.Container(
            content=contenido,
            bgcolor=COLOR_TARJETA,
            border=ft.Border.all(1, COLOR_BORDE),
            border_radius=RADIO_TARJETA,
            padding=relleno,
            expand=expandir,
        )

    # Propósito: crear una pastilla (badge) de estado con icono opcional.
    # Parámetros:
    #   texto: etiqueta visible dentro de la pastilla.
    #   color_texto: color hexadecimal del texto e icono.
    #   color_fondo: color hexadecimal de fondo de la pastilla.
    #   color_borde: color hexadecimal del borde de 1px (opcional).
    #   icono: identificador de icono de ft.Icons (opcional).
    # Resultado esperado: instancia de ft.Container con formato de pastilla.
    @staticmethod
    def crear_pastilla(texto, color_texto, color_fondo, color_borde=None, icono=None):
        elementos = []
        if icono is not None:
            elementos.append(ft.Icon(icono, size=14, color=color_texto))
        elementos.append(
            ft.Text(
                value=texto,
                size=12,
                weight=ft.FontWeight.W_600,
                color=color_texto,
                no_wrap=True,
            )
        )
        borde_aplicado = None
        if color_borde is not None:
            borde_aplicado = ft.Border.all(1, color_borde)
        return ft.Container(
            content=ft.Row(
                controls=elementos,
                spacing=6,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                tight=True,
            ),
            bgcolor=color_fondo,
            border=borde_aplicado,
            border_radius=RADIO_PASTILLA,
            padding=ft.Padding.symmetric(horizontal=12, vertical=6),
        )
