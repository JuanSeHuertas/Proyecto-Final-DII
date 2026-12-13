# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/ui/controllers/main_controller.py
# Propósito: coordinar el estado compartido, los modelos del dominio y la
# vista principal (MainLayout) siguiendo estrictamente el patrón MVC.

from src.ui.controllers.agente_controller import AgenteController
from src.ui.controllers.consistencia_controller import ConsistenciaController
from src.ui.controllers.dijkstra_controller import DijkstraController
from src.ui.controllers.rendimiento_controller import RendimientoController
from src.ui.models.agente_model import AgenteModel
from src.ui.models.app_state_model import AppStateModel
from src.ui.models.consistencia_model import ConsistenciaModel
from src.ui.models.dijkstra_model import DijkstraModel
from src.ui.models.rendimiento_model import RendimientoModel
from src.ui.views.main_layout import MainLayout


class MainController:
    """Controlador principal MVC que enlaza modelos y vista raíz en Flet."""

    # Propósito: instanciar el estado global, los modelos de dominio y la vista
    # principal, registrando la escucha de cambios sobre AppStateModel.
    # Parámetros:
    #   page: instancia de ft.Page de Flet al iniciar la aplicación.
    # Resultado esperado: instancia de MainController lista para llamar a iniciar().
    def __init__(self, page):
        self._page = page
        self._app_state = AppStateModel()
        self._dijkstra_model = DijkstraModel(self._app_state)
        self._agente_model = AgenteModel(self._app_state)
        self._rendimiento_model = RendimientoModel()
        self._consistencia_model = ConsistenciaModel(self._app_state)

        self._vista = MainLayout(
            on_cambio_pestana=self.manejar_cambio_pestana,
            on_refrescar_ollama=self.refrescar_ollama_async,
        )
        self._dijkstra_controller = DijkstraController(
            page=self._page,
            app_state=self._app_state,
            dijkstra_model=self._dijkstra_model,
        )
        self._agente_controller = AgenteController(
            page=self._page,
            app_state=self._app_state,
            agente_model=self._agente_model,
        )
        self._rendimiento_controller = RendimientoController(
            page=self._page,
            rendimiento_model=self._rendimiento_model,
        )
        self._consistencia_controller = ConsistenciaController(
            page=self._page,
            app_state=self._app_state,
            agente_model=self._agente_model,
            consistencia_model=self._consistencia_model,
        )
        self._vista.registrar_vista_pestana(0, self._dijkstra_controller.obtener_vista())
        self._vista.registrar_vista_pestana(1, self._agente_controller.obtener_vista())
        self._vista.registrar_vista_pestana(2, self._rendimiento_controller.obtener_vista())
        self._vista.registrar_vista_pestana(3, self._consistencia_controller.obtener_vista())
        self._app_state.registrar_listener(self._al_cambiar_estado_global)

    # Propósito: devolver la instancia compartida de AppStateModel.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de AppStateModel.
    def obtener_app_state(self):
        return self._app_state

    # Propósito: devolver el modelo de Dijkstra para futuras subvistas/controladores.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de DijkstraModel.
    def obtener_dijkstra_model(self):
        return self._dijkstra_model

    # Propósito: devolver el modelo del Agente IA para futuras subvistas/controladores.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de AgenteModel.
    def obtener_agente_model(self):
        return self._agente_model

    # Propósito: devolver el modelo de Rendimiento para futuras subvistas/controladores.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de RendimientoModel.
    def obtener_rendimiento_model(self):
        return self._rendimiento_model

    # Propósito: devolver el modelo de Consistencia para futuras subvistas/controladores.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ConsistenciaModel.
    def obtener_consistencia_model(self):
        return self._consistencia_model

    # Propósito: devolver la vista principal (MainLayout) gestionada por el controlador.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de MainLayout.
    def obtener_vista(self):
        return self._vista

    # Propósito: devolver el controlador de la Vista 1 (Dijkstra).
    # Parámetros: ninguno.
    # Resultado esperado: instancia de DijkstraController.
    def obtener_dijkstra_controller(self):
        return self._dijkstra_controller

    # Propósito: devolver el controlador de la Vista 2 (Agente IA Local).
    # Parámetros: ninguno.
    # Resultado esperado: instancia de AgenteController.
    def obtener_agente_controller(self):
        return self._agente_controller

    # Propósito: devolver el controlador de la Vista 3 (Rendimiento).
    # Parámetros: ninguno.
    # Resultado esperado: instancia de RendimientoController.
    def obtener_rendimiento_controller(self):
        return self._rendimiento_controller

    # Propósito: devolver el controlador de la Vista 4 (Consistencia IA).
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ConsistenciaController.
    def obtener_consistencia_controller(self):
        return self._consistencia_controller

    # Propósito: montar el layout principal en la página, sincronizar el estado
    # inicial del grafo, inicializar las 4 vistas MVC y verificar Ollama.
    # Parámetros: ninguno.
    # Resultado esperado: None (actualiza la interfaz en pantalla).
    def iniciar(self):
        self._sincronizar_pastilla_grafo()
        self._page.add(self._vista.obtener_vista_raiz())
        self._dijkstra_controller.inicializar()
        self._agente_controller.inicializar()
        self._rendimiento_controller.inicializar()
        self._consistencia_controller.inicializar()
        self._page.update()
        self.refrescar_ollama_async()

    # Propósito: sincronizar la pastilla de estado del grafo en el AppBar con
    # el estado real mantenido por AppStateModel.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def _sincronizar_pastilla_grafo(self):
        modificado = self._app_state.esta_grafo_modificado()
        etiqueta = self._app_state.obtener_etiqueta_estado_grafo()
        self._vista.actualizar_estado_grafo(modificado, etiqueta)

    # Propósito: sincronizar la pastilla de Ollama en el AppBar con el estado
    # de conexión y el tag exacto del modelo activo en AppStateModel.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def _sincronizar_pastilla_ollama(self):
        conectado = self._app_state.esta_ollama_conectado()
        modelo = self._app_state.obtener_modelo_ollama()
        mensaje = self._app_state.obtener_mensaje_ollama()
        self._vista.actualizar_estado_ollama(conectado, modelo, mensaje)

    # Propósito: reaccionar a las notificaciones emitidas por AppStateModel y
    # reflejarlas en la vista principal.
    # Parámetros:
    #   evento: tipo de evento emitido ("grafo", "modelo" u "ollama").
    # Resultado esperado: None.
    def _al_cambiar_estado_global(self, evento):
        if evento == "grafo":
            self._sincronizar_pastilla_grafo()
        elif evento == "modelo" or evento == "ollama":
            self._sincronizar_pastilla_ollama()
        self._page.update()

    # Propósito: cambiar la pestaña activa cuando el usuario interactúa con el
    # NavigationRail.
    # Parámetros:
    #   indice: índice entero de la pestaña elegida (0 a 3).
    # Resultado esperado: None.
    def manejar_cambio_pestana(self, indice):
        self._vista.mostrar_pestana(indice)
        self._page.update()

    # Propósito: consultar a Ollama de forma síncrona mediante AgenteModel
    # (actualiza automáticamente AppStateModel y la pastilla del AppBar).
    # Parámetros: ninguno.
    # Resultado esperado: lista de modelos detectados o lista de respaldo.
    def verificar_ollama(self):
        return self._agente_model.consultar_modelos_ollama()

    # Propósito: ejecutar la verificación de Ollama en un hilo en segundo plano
    # para evitar bloquear el arranque o la respuesta de la interfaz gráfica.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def refrescar_ollama_async(self):
        self._page.run_thread(self.verificar_ollama)
