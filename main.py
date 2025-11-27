import heapq
from typing import List, Dict, Tuple, Any

# ==============================================================================
# Definición de Estados y Prioridades
# ==============================================================================
ESTADOS_VALIDOS = ["Nuevo", "En Triage", "En Espera", "En Consulta", "Terminado"]
PRIORIDADES = {
    "Emergencia (1)": 1,
    "Urgencia (2)": 2,
    "Prioritario (3)": 3,
    "No Urgente (4)": 4
}


# La prioridad más baja (número 1) indica la mayor urgencia.

# ==============================================================================
# Clase Paciente
# ==============================================================================
class Paciente:
    """
    Representa a un paciente en el sistema de atención.
    """

    def __init__(self, id_paciente: int, nombre: str, sintoma: str, prioridad_valor: int):
        self.id = id_paciente
        self.nombre = nombre
        self.sintoma = sintoma
        # El valor de prioridad se usa para el heap. Se invierte para simular Max-Heap
        # (números más bajos - mayor urgencia - salen primero).
        self.prioridad = prioridad_valor
        self.estado = "Nuevo"

    def __lt__(self, other):
        """
        Define el comportamiento de comparación: Prioridad más baja va primero.
        Necesario para el heapq (Min-Heap).
        """
        return self.prioridad < other.prioridad

    def __repr__(self) -> str:
        """
        Representación de cadena para visualización.
        """
        return f"ID: {self.id} | Nombre: {self.nombre} | Prioridad: {self.prioridad} | Estado: {self.estado}"

    def a_dict(self) -> Dict[str, Any]:
        """ Convierte el objeto Paciente a un diccionario para facilitar la búsqueda. """
        return {
            'id': self.id,
            'nombre': self.nombre,
            'sintoma': self.sintoma,
            'prioridad': self.prioridad,
            'estado': self.estado
        }


# ==============================================================================
# Clase SistemaAtencion (Gestor de Procesos)
# ==============================================================================
class SistemaAtencion:
    """
    Gestiona la cola de pacientes usando una cola de prioridad (heap).
    """

    def __init__(self):
        # Cola de prioridad (Min-Heap) para triage: (prioridad, Paciente)
        self.cola_espera: List[Paciente] = []
        # Diccionario para acceso rápido a pacientes por ID: {id: Paciente}
        self.pacientes_registrados: Dict[int, Paciente] = {}
        self._next_id = 1

    def agregar_paciente(self, nombre: str, sintoma: str, prioridad_texto: str) -> str:
        """
        Implementa el pseudocódigo para agregar un proceso/paciente.
        Asigna ID, crea el objeto y lo inserta en la cola de prioridad.
        """
        prioridad_valor = PRIORIDADES.get(prioridad_texto, 4)  # Default No Urgente

        # 1. Crear un nuevo objeto Paciente.
        nuevo_paciente = Paciente(self._next_id, nombre, sintoma, prioridad_valor)

        # 2. Inicializar el estado y registrar el paciente.
        nuevo_paciente.estado = "En Triage"
        self.pacientes_registrados[self._next_id] = nuevo_paciente
        self._next_id += 1

        # 3. Insertar en la cola de prioridad.
        # heapq push mantiene la propiedad Min-Heap.
        heapq.heappush(self.cola_espera, nuevo_paciente)

        return f"Paciente {nombre} agregado con ID {nuevo_paciente.id} y Prioridad {prioridad_valor}."

    def atender_siguiente_paciente(self) -> str:
        """
        Extrae y atiende al paciente con la máxima prioridad.
        """
        if not self.cola_espera:
            return "No hay pacientes en la cola de espera."

        # Extrae el paciente con la prioridad más alta (el valor más bajo).
        paciente_a_atender = heapq.heappop(self.cola_espera)

        # Cambia el estado en el registro general.
        paciente_a_atender.estado = "En Consulta"

        return f"ATENDIENDO: Paciente ID {paciente_a_atender.id}, {paciente_a_atender.nombre}. Estado: En Consulta."

    def cambiar_estado_paciente(self, id_paciente: int, nuevo_estado: str) -> str:
        """
        Implementa el pseudocódigo para cambiar el estado de un proceso/paciente.
        Utiliza el Diccionario para acceso rápido.
        """
        # 1. Buscar el Paciente por su ID usando el Diccionario (O(1)).
        paciente = self.pacientes_registrados.get(id_paciente)

        # 2. Verificar si el paciente existe.
        if paciente is None:
            return f"Error: Paciente con ID {id_paciente} no encontrado."

        # 3. Validar la transición y el estado.
        if nuevo_estado not in ESTADOS_VALIDOS:
            return f"Error: Estado '{nuevo_estado}' no es válido. Opciones: {ESTADOS_VALIDOS}"

        # 4. Lógica de negocio/Regla de transición (simple)
        if paciente.estado == "Terminado" and nuevo_estado != "Terminado":
            return "Advertencia: El paciente ya ha sido dado de alta/terminado."

        # 5. Actualizar el estado.
        estado_anterior = paciente.estado
        paciente.estado = nuevo_estado

        # Nota: La actualización del estado NO afecta el orden en la cola de prioridad,
        # solo se actualiza el objeto en el diccionario.

        return f"Estado de paciente {paciente.nombre} (ID {id_paciente}) cambiado de '{estado_anterior}' a '{nuevo_estado}'."

    def mostrar_cola_espera(self) -> List[Tuple[int, str]]:
        """
        Muestra la cola de espera ordenada por prioridad (solo lectura).
        """
        # Creando una copia ordenada para mostrar sin modificar el heap
        cola_ordenada = sorted(self.cola_espera)

        print("\n--- Cola de Espera (Orden de Atención) ---")
        if not cola_ordenada:
            print("La cola de espera está vacía.")
            return []

        return [(p.id, f"{p.nombre} (P{p.prioridad}) - Estado: {p.estado}") for p in cola_ordenada]


# ==============================================================================
# Simulación de Ejecución y Pruebas
# ==============================================================================
if __name__ == "__main__":
    sistema = SistemaAtencion()
    print("--- Inicializando Sistema de Atención al Paciente ---")

    # 1. Pruebas de Inserción (Agregar Proceso/Paciente)
    print("\n[PRUEBA 1: Registro de pacientes]")
    print(sistema.agregar_paciente("Laura Torres", "Dolor de cabeza severo", "Urgencia (2)"))
    print(sistema.agregar_paciente("Juan Pérez", "Control de rutina", "No Urgente (4)"))
    print(sistema.agregar_paciente("María Gómez", "Fractura expuesta", "Emergencia (1)"))
    print(sistema.agregar_paciente("Pedro Ruiz", "Fiebre y tos", "Prioritario (3)"))

    print("\nEstado actual de la cola:")
    for id, desc in sistema.mostrar_cola_espera():
        print(f"-> {desc}")

    # 2. Prueba de Ejecución (Atender Siguiente/Máxima Prioridad)
    print("\n[PRUEBA 2: Atender al paciente de máxima prioridad]")
    print(sistema.atender_siguiente_paciente())  # Debería ser María (P1)

    print("\nEstado de la cola después de atender:")
    for id, desc in sistema.mostrar_cola_espera():
        print(f"-> {desc}")

    # Verificamos que el estado de María cambió
    maria_id = 3
    print(f"\nEstado de María en el registro general: {sistema.pacientes_registrados[maria_id].estado}")

    # 3. Prueba de Cambio de Estado (Cambiar estado del Proceso)
    print("\n[PRUEBA 3: Cambios de estado en el registro general (O(1))]")
    juan_id = 2
    print(sistema.cambiar_estado_paciente(juan_id, "En Consulta"))  # Juan (P4)
    print(sistema.cambiar_estado_paciente(maria_id, "Terminado"))  # María (P1)

    # 4. Prueba de Validación de Datos (Error)
    print("\n[PRUEBA 4: Pruebas de validación]")
    print(sistema.cambiar_estado_paciente(999, "En Consulta"))  # ID no existe
    print(sistema.cambiar_estado_paciente(juan_id, "Estado Falso"))  # Estado no válido

    print("\n--- Simulación Finalizada ---")