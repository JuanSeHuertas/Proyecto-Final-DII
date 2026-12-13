# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: tests/test_verificar_requisitos.py
# Propósito: pruebas unitarias del verificador de requisitos e instalador.

import io
import json
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from src import verificar_requisitos as requisitos


class PruebasRequisitos(unittest.TestCase):
    def test_detecta_version_incompatible_y_dependencia_transitiva(self):
        with tempfile.TemporaryDirectory() as directorio:
            archivo = Path(directorio) / "requirements.txt"
            archivo.write_text("principal>=2\n", encoding="utf-8")

            def version(nombre):
                if nombre == "principal":
                    return "1.0"
                raise requisitos.importlib.metadata.PackageNotFoundError(nombre)

            with patch.object(requisitos, "REQUISITOS", archivo), \
                    patch.object(requisitos.importlib.metadata, "version", side_effect=version), \
                    patch.object(requisitos.importlib.metadata, "requires", return_value=["secundario>=3"]):
                faltantes = requisitos.revisar_paquetes()
        self.assertIn("principal>=2 (instalado: 1.0)", faltantes)
        self.assertIn("secundario>=3", faltantes)

    def test_sin_pip_pide_tambien_paquetes(self):
        with patch.object(requisitos.importlib.util, "find_spec", return_value=None):
            self.assertEqual(requisitos.revisar_paquetes(), ["pip y los paquetes de requirements.txt"])

    def test_arranca_si_todo_esta_disponible(self):
        with patch.object(requisitos, "revisar_paquetes", return_value=[]), \
                patch.object(requisitos, "consultar_modelos", return_value=[requisitos.MODELO_OLLAMA]), \
                patch.object(requisitos, "buscar_ollama", return_value=None), \
                patch.object(requisitos, "_dialogo") as dialogo:
            self.assertTrue(requisitos.preparar_entorno())
            dialogo.assert_not_called()

    def test_rechazar_no_descarga_ni_instala(self):
        with patch.object(requisitos, "revisar_paquetes", return_value=["flet>=1.1.4"]), \
                patch.object(requisitos, "consultar_modelos", return_value=None), \
                patch.object(requisitos, "buscar_ollama", return_value=None), \
                patch.object(requisitos, "_dialogo", return_value=False) as dialogo, \
                patch.object(requisitos, "_ejecutar_instalacion") as instalacion:
            self.assertFalse(requisitos.preparar_entorno())
            self.assertIn("flet", dialogo.call_args.args[0])
            self.assertIn(requisitos.MODELO_OLLAMA, dialogo.call_args.args[0])
            instalacion.assert_not_called()

    def test_instala_dependencias_inicia_servicio_y_descarga_modelo(self):
        def ejecutar_accion(accion):
            return accion()

        with patch.object(requisitos, "revisar_paquetes", side_effect=[["flet"], []]), \
                patch.object(requisitos, "consultar_modelos", side_effect=[None, [], [requisitos.MODELO_OLLAMA]]), \
                patch.object(requisitos, "buscar_ollama", return_value=None), \
                patch.object(requisitos, "_dialogo", return_value=True), \
                patch.object(requisitos, "_ejecutar_instalacion", side_effect=ejecutar_accion), \
                patch.object(requisitos, "_ejecutar") as ejecutar, \
                patch.object(requisitos, "_instalar_ollama", return_value="ollama") as instalar, \
                patch.object(requisitos, "_iniciar_ollama") as iniciar, \
                patch.object(requisitos, "_descargar_modelo") as descargar:
            self.assertTrue(requisitos.preparar_entorno())
            self.assertEqual(ejecutar.call_count, 2)
            instalar.assert_called_once()
            iniciar.assert_called_once_with("ollama")
            descargar.assert_called_once()

    def test_descarga_modelo_sin_ejecutable_si_servicio_esta_activo(self):
        def ejecutar_accion(accion):
            return accion()

        with patch.object(requisitos, "revisar_paquetes", return_value=[]), \
                patch.object(requisitos, "consultar_modelos", side_effect=[[], [], [requisitos.MODELO_OLLAMA]]), \
                patch.object(requisitos, "buscar_ollama", return_value=None), \
                patch.object(requisitos, "_dialogo", return_value=True), \
                patch.object(requisitos, "_ejecutar_instalacion", side_effect=ejecutar_accion), \
                patch.object(requisitos, "_instalar_ollama") as instalar, \
                patch.object(requisitos, "_descargar_modelo") as descargar:
            self.assertTrue(requisitos.preparar_entorno())
            instalar.assert_not_called()
            descargar.assert_called_once()

    def test_error_de_instalacion_no_abre_aplicacion(self):
        with patch.object(requisitos, "revisar_paquetes", return_value=["requests"]), \
                patch.object(requisitos, "consultar_modelos", return_value=[requisitos.MODELO_OLLAMA]), \
                patch.object(requisitos, "buscar_ollama", return_value=None), \
                patch.object(requisitos, "_dialogo", return_value=True) as dialogo, \
                patch.object(requisitos, "_ejecutar_instalacion", side_effect=RuntimeError("sin red")):
            self.assertFalse(requisitos.preparar_entorno())
            self.assertIn("sin red", dialogo.call_args.args[0])

    def test_descarga_modelo_por_api(self):
        respuesta = MagicMock()
        respuesta.__enter__.return_value = io.BytesIO(json.dumps({"status": "success"}).encode())
        cliente = MagicMock()
        cliente.open.return_value = respuesta
        with patch.object(requisitos.urllib.request, "build_opener", return_value=cliente):
            requisitos._descargar_modelo()
        solicitud = cliente.open.call_args.args[0]
        self.assertEqual(solicitud.full_url, requisitos.URL_BASE_OLLAMA + "/api/pull")
        self.assertEqual(json.loads(solicitud.data)["model"], requisitos.MODELO_OLLAMA)

    def test_instalador_extrae_archivo_seguro(self):
        contenido = io.BytesIO()
        with tarfile.open(fileobj=contenido, mode="w") as archivo:
            ejecutable = tarfile.TarInfo("bin/ollama")
            ejecutable.mode = 0o755
            ejecutable.size = 4
            archivo.addfile(ejecutable, io.BytesIO(b"test"))
        def devolver_descarga(descarga):
            return descarga

        zstandard = MagicMock()
        zstandard.ZstdDecompressor.return_value.stream_reader.side_effect = devolver_descarga
        with tempfile.TemporaryDirectory() as directorio, \
                patch.object(requisitos, "DIRECTORIO_OLLAMA", Path(directorio)), \
                patch.object(requisitos, "_ejecutar"), \
                patch.object(requisitos.shutil, "which", return_value=None), \
                patch.object(requisitos.urllib.request, "urlopen", return_value=io.BytesIO(contenido.getvalue())), \
                patch.object(requisitos.platform, "machine", return_value="x86_64"), \
                patch.object(requisitos.sys, "platform", "linux"), \
                patch.dict(sys.modules, {"zstandard": zstandard}):
            resultado = requisitos._instalar_ollama()
            self.assertEqual(resultado, str(Path(directorio) / "bin" / "ollama"))

    def test_instalador_rechaza_rutas_fuera_del_directorio(self):
        contenido = io.BytesIO()
        with tarfile.open(fileobj=contenido, mode="w") as archivo:
            elemento = tarfile.TarInfo("../fuera")
            archivo.addfile(elemento)
        def devolver_descarga(descarga):
            return descarga

        zstandard = MagicMock()
        zstandard.ZstdDecompressor.return_value.stream_reader.side_effect = devolver_descarga
        with tempfile.TemporaryDirectory() as directorio, \
                patch.object(requisitos, "DIRECTORIO_OLLAMA", Path(directorio)), \
                patch.object(requisitos, "_ejecutar"), \
                patch.object(requisitos.urllib.request, "urlopen", return_value=io.BytesIO(contenido.getvalue())), \
                patch.object(requisitos.platform, "machine", return_value="x86_64"), \
                patch.object(requisitos.sys, "platform", "linux"), \
                patch.dict(sys.modules, {"zstandard": zstandard}):
            with self.assertRaisesRegex(RuntimeError, "ruta no segura"):
                requisitos._instalar_ollama()


if __name__ == "__main__":
    unittest.main()
