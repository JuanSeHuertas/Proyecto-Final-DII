# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/verificar_requisitos.py
# Propósito: verificar dependencias de Python, servicio Ollama y modelo local
# antes de iniciar la aplicación de escritorio.

import importlib.metadata
import importlib.util
import json
import os
from pathlib import Path
import platform
import queue
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import urllib.error
import urllib.request

from src.configuracion import MODELO_OLLAMA, URL_BASE_OLLAMA


RAIZ = Path(__file__).resolve().parent.parent
REQUISITOS = RAIZ / "requirements.txt"
URL_MODELOS = URL_BASE_OLLAMA + "/api/tags"
DIRECTORIO_OLLAMA = Path.home() / ".local" / "ollama"


# Propósito: comprobar que pip y todos los paquetes de requirements.txt estén instalados con versiones compatibles.
# Parámetros: ninguno.
# Resultado esperado: lista de cadenas describiendo los paquetes faltantes o incompatibles.
def revisar_paquetes():
    if importlib.util.find_spec("pip") is None:
        return ["pip y los paquetes de requirements.txt"]

    from pip._vendor.packaging.requirements import Requirement

    pendientes = []
    for linea in REQUISITOS.read_text(encoding="utf-8").splitlines():
        linea = linea.split("#", 1)[0].strip()
        if linea:
            pendientes.append(Requirement(linea))

    faltantes = []
    revisados = set()
    while pendientes:
        requisito = pendientes.pop()
        if requisito.marker and not requisito.marker.evaluate({"extra": ""}):
            continue
        clave = str(requisito)
        if clave in revisados:
            continue
        revisados.add(clave)
        try:
            version = importlib.metadata.version(requisito.name)
        except importlib.metadata.PackageNotFoundError:
            faltantes.append(str(requisito))
            continue
        if version not in requisito.specifier:
            faltantes.append(f"{requisito} (instalado: {version})")
        dependencias = importlib.metadata.requires(requisito.name) or []
        pendientes.extend(Requirement(dependencia) for dependencia in dependencias)
    try:
        flet = importlib.metadata.version("flet")
        escritorio = importlib.metadata.version("flet-desktop")
        if flet != escritorio:
            faltantes.append(f"flet-desktop=={flet} (instalado: {escritorio})")
    except importlib.metadata.PackageNotFoundError:
        pass
    return faltantes


# Propósito: consultar el endpoint /api/tags de Ollama local para listar los modelos descargados.
# Parámetros: ninguno.
# Resultado esperado: lista de nombres de modelos o None si el servicio no responde.
def consultar_modelos():
    try:
        cliente = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with cliente.open(URL_MODELOS, timeout=3) as respuesta:
            datos = json.load(respuesta)
        return [modelo["name"] for modelo in datos["models"]]
    except (OSError, ValueError, KeyError, TypeError):
        return None


# Propósito: localizar el ejecutable de Ollama en el PATH del sistema o en ~/.local/ollama.
# Parámetros: ninguno.
# Resultado esperado: ruta al ejecutable o None si no se encontró.
def buscar_ollama():
    ejecutable = shutil.which("ollama")
    if ejecutable:
        return ejecutable
    local = DIRECTORIO_OLLAMA / "bin" / "ollama"
    if local.is_file() and os.access(local, os.X_OK):
        return str(local)
    return None


# Propósito: mostrar un cuadro de diálogo de aviso o confirmación (con respaldo en consola).
# Parámetros:
#   mensaje: texto a mostrar al usuario.
#   confirmar: si es True solicita confirmación sí/no.
# Resultado esperado: booleano si confirmar=True, o None si solo es aviso.
def _dialogo(mensaje, confirmar=False):
    try:
        import tkinter as tk
        from tkinter import messagebox

        ventana = tk.Tk()
        ventana.withdraw()
        ventana.attributes("-topmost", True)
        try:
            if confirmar:
                return messagebox.askyesno("Requisitos del programa", mensaje, parent=ventana)
            messagebox.showerror("Requisitos del programa", mensaje, parent=ventana)
            return None
        finally:
            ventana.destroy()
    except Exception:
        print(mensaje, file=sys.stderr)
        if confirmar and sys.stdin is not None and sys.stdin.isatty():
            return input("¿Continuar? [s/N]: ").strip().lower() in ("s", "si", "sí")
        return False


# Propósito: ignorar el evento de cierre manual de la ventana mientras corre la instalación.
# Parámetros: ninguno.
# Resultado esperado: None.
def _ignorar_cierre():
    return None


# Propósito: ejecutar una función de instalación mostrando una barra de progreso en Tkinter (o consola).
# Parámetros:
#   accion: función sin argumentos que realiza la instalación.
# Resultado esperado: None (propaga cualquier excepción ocurrida en accion).
def _ejecutar_instalacion(accion):
    try:
        import tkinter as tk
        from tkinter import ttk

        ventana = tk.Tk()
    except Exception:
        print("Preparando dependencias; esto puede tardar varios minutos...", flush=True)
        accion()
        return

    ventana.title("Preparando dependencias")
    ventana.resizable(False, False)
    ventana.protocol("WM_DELETE_WINDOW", _ignorar_cierre)
    ttk.Label(ventana, text="Instalando dependencias. Esto puede tardar varios minutos.", padding=20).pack()
    progreso = ttk.Progressbar(ventana, mode="indeterminate", length=340)
    progreso.pack(padx=20, pady=(0, 20))
    progreso.start()
    resultado = queue.Queue()

    # Propósito: ejecutar la acción de instalación dentro del hilo secundario.
    # Parámetros: ninguno.
    # Resultado esperado: None (coloca el error o None en la cola resultado).
    def trabajar():
        try:
            accion()
            resultado.put(None)
        except Exception as error:
            resultado.put(error)

    # Propósito: revisar periódicamente si el hilo de instalación terminó y cerrar la ventana.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def comprobar():
        try:
            error = resultado.get_nowait()
        except queue.Empty:
            ventana.after(200, comprobar)
            return
        ventana.destroy()
        if error is not None:
            errores.append(error)

    errores = []
    threading.Thread(target=trabajar, daemon=True).start()
    ventana.after(200, comprobar)
    ventana.mainloop()
    if errores:
        raise errores[0]


# Propósito: ejecutar un comando de sistema capturando salida combinada y validando el código de retorno.
# Parámetros:
#   comando: lista de argumentos del comando a ejecutar.
# Resultado esperado: None (lanza RuntimeError si el comando falla).
def _ejecutar(comando):
    resultado = subprocess.run(comando, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if resultado.returncode:
        raise RuntimeError(f"Falló {' '.join(comando)}:\n{resultado.stdout[-3000:]}")


# Propósito: descargar y extraer Ollama de forma segura en ~/.local/ollama en Linux x86_64/arm64.
# Parámetros: ninguno.
# Resultado esperado: ruta al ejecutable instalado de Ollama.
def _instalar_ollama():
    arquitecturas = {"x86_64": "amd64", "aarch64": "arm64"}
    arquitectura = arquitecturas.get(platform.machine().lower())
    if sys.platform != "linux" or arquitectura is None:
        raise RuntimeError("Instala Ollama desde https://ollama.com/download y vuelve a iniciar el programa.")

    _ejecutar([sys.executable, "-m", "pip", "install", "zstandard"])
    importlib.invalidate_caches()
    import zstandard

    url = f"https://ollama.com/download/ollama-linux-{arquitectura}.tar.zst"
    DIRECTORIO_OLLAMA.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryFile() as descarga:
        with urllib.request.urlopen(url, timeout=60) as respuesta:
            shutil.copyfileobj(respuesta, descarga)
        descarga.seek(0)
        with zstandard.ZstdDecompressor().stream_reader(descarga) as descomprimido:
            with tarfile.open(fileobj=descomprimido, mode="r|") as archivo:
                for elemento in archivo:
                    destino = (DIRECTORIO_OLLAMA / elemento.name).resolve()
                    if not destino.is_relative_to(DIRECTORIO_OLLAMA.resolve()):
                        raise RuntimeError("El archivo de Ollama contiene una ruta no segura.")
                    if elemento.issym() or elemento.islnk():
                        if elemento.issym():
                            base = destino.parent
                        else:
                            base = DIRECTORIO_OLLAMA
                        if not (base / elemento.linkname).resolve().is_relative_to(DIRECTORIO_OLLAMA.resolve()):
                            raise RuntimeError("El archivo de Ollama contiene un enlace no seguro.")
                    if not (elemento.isfile() or elemento.isdir() or elemento.issym() or elemento.islnk()):
                        raise RuntimeError("El archivo de Ollama contiene un elemento no admitido.")
                    archivo.extract(elemento, path=DIRECTORIO_OLLAMA)
    ejecutable = buscar_ollama()
    if ejecutable is None:
        raise RuntimeError("La instalación de Ollama no produjo un ejecutable utilizable.")
    return ejecutable


# Propósito: iniciar el servicio local de Ollama en segundo plano y esperar hasta que responda.
# Parámetros:
#   ejecutable: ruta al binario de Ollama.
# Resultado esperado: None (lanza RuntimeError si no responde en 30 segundos).
def _iniciar_ollama(ejecutable):
    proceso = subprocess.Popen(
        [ejecutable, "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    limite = time.monotonic() + 30
    while time.monotonic() < limite:
        if consultar_modelos() is not None:
            return
        if proceso.poll() is not None:
            break
        time.sleep(0.5)
    raise RuntimeError("No se pudo iniciar Ollama en http://127.0.0.1:11434.")


# Propósito: solicitar a Ollama la descarga del modelo definido en configuracion.py mediante /api/pull.
# Parámetros: ninguno.
# Resultado esperado: None (lanza RuntimeError si la descarga falla).
def _descargar_modelo():
    datos = json.dumps({"model": MODELO_OLLAMA, "stream": False}).encode("utf-8")
    solicitud = urllib.request.Request(
        URL_BASE_OLLAMA + "/api/pull", data=datos,
        headers={"Content-Type": "application/json"}, method="POST",
    )
    cliente = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with cliente.open(solicitud, timeout=3600) as respuesta:
        resultado = json.load(respuesta)
    if resultado.get("status") != "success":
        raise RuntimeError("No se pudo descargar el modelo: " + str(resultado.get("error", resultado)))


# Propósito: comprobar Python, paquetes, servicio Ollama y modelo local antes de abrir Flet.
# Parámetros: ninguno.
# Resultado esperado: True si el entorno quedó listo, False si el usuario canceló o hubo error.
def preparar_entorno():
    if sys.version_info < (3, 10):
        _dialogo("Se necesita Python 3.10 o superior. Instálalo desde https://www.python.org/downloads/ y vuelve a ejecutar el programa.")
        return False
    try:
        faltantes = revisar_paquetes()
        modelos = consultar_modelos()
        ejecutable = buscar_ollama()
    except (OSError, ImportError, ValueError) as error:
        _dialogo(f"No se pudieron comprobar los requisitos: {error}")
        return False

    acciones = []
    if faltantes:
        acciones.append("Instalar o actualizar paquetes Python: " + ", ".join(faltantes))
    if modelos is None:
        if ejecutable is None:
            acciones.append("Descargar e instalar Ollama para el usuario (aproximadamente 1,7 GB) y el paquete Python zstandard.")
        else:
            acciones.append("Iniciar el servicio local de Ollama.")
    if modelos is None or MODELO_OLLAMA not in modelos:
        acciones.append(f"Comprobar y, si falta, descargar el modelo {MODELO_OLLAMA} (aproximadamente 400 MB).")
    if not acciones:
        return True
    mensaje = "Faltan requisitos para iniciar el programa:\n\n- " + "\n- ".join(acciones)
    mensaje += "\n\n¿Deseas continuar? Se necesita conexión a internet para las descargas."
    if not _dialogo(mensaje, confirmar=True):
        return False

    # Propósito: instalar los paquetes faltantes, iniciar Ollama y descargar el modelo requerido.
    # Parámetros: ninguno.
    # Resultado esperado: None (lanza RuntimeError si algún requisito sigue faltando).
    def instalar():
        if importlib.util.find_spec("pip") is None:
            _ejecutar([sys.executable, "-m", "ensurepip", "--upgrade"])
            importlib.invalidate_caches()
        if faltantes:
            _ejecutar([sys.executable, "-m", "pip", "install", "-r", str(REQUISITOS)])
            version_flet = importlib.metadata.version("flet")
            _ejecutar([sys.executable, "-m", "pip", "install", f"flet-desktop=={version_flet}"])
        ollama = ejecutable
        if modelos is None:
            if ollama is None:
                ollama = _instalar_ollama()
            _iniciar_ollama(ollama)
        modelos_actuales = consultar_modelos()
        if modelos_actuales is None:
            raise RuntimeError("Ollama no responde después de iniciar el servicio.")
        if MODELO_OLLAMA not in modelos_actuales:
            _descargar_modelo()
        pendientes = revisar_paquetes()
        modelos_finales = consultar_modelos()
        if pendientes or modelos_finales is None or MODELO_OLLAMA not in modelos_finales:
            raise RuntimeError("Todavía faltan requisitos: " + ", ".join(pendientes or [MODELO_OLLAMA]))

    try:
        _ejecutar_instalacion(instalar)
    except Exception as error:
        _dialogo(f"No se pudo preparar el entorno:\n{error}")
        return False
    return True
