from src.domain.entities import BloqueMemoria, Eclon, Turno
from src.domain.ports import ChatParserPort, MemoriaRepositoryPort
from src.domain.value_objects import NombrePersona, PlanSuscripcion


class IndexarEclonUseCase:
    def __init__(
        self,
        parser: ChatParserPort,
        memoria_repo: MemoriaRepositoryPort,
    ):
        self._parser = parser
        self._memoria_repo = memoria_repo

    def ejecutar(
        self,
        id_eclon: str,
        ruta_archivo: str,
        nombre_objetivo: str,
        plan: PlanSuscripcion,
        tamano_bloque: int = 8,
    ) -> Eclon:
        nombre = NombrePersona(nombre_objetivo).valor

        # 1. Parseamos el historial completo usando el adaptador inyectado
        turnos = self._parser.parsear(ruta_archivo, nombre)
        if len(turnos) < 2:
            raise ValueError(
                f"Se encontraron muy pocos turnos ({len(turnos)}). "
                f"Verifica que '{nombre}' coincida exactamente con el archivo."
            )

        # 2. Aplicamos la regla de negocio del plan (nos quedamos con los más recientes)
        if len(turnos) > plan.max_turnos_indexados:
            turnos = turnos[-plan.max_turnos_indexados :]

        # 3. Agrupamos en bloques de conversación para preservar el contexto (pregunta + respuesta)
        bloques = self._crear_bloques(turnos, tamano_bloque)

        # 4. Guardamos en la base de datos vectorial aislados por id_eclon
        self._memoria_repo.guardar_bloques(id_eclon, bloques)

        return Eclon(
            id_eclon=id_eclon,
            nombre_objetivo=nombre,
        )

    def _crear_bloques(self, turnos: list[Turno], tamano_bloque: int) -> list[BloqueMemoria]:
        bloques: list[BloqueMemoria] = []
        for i in range(0, len(turnos), tamano_bloque):
            fragmento = turnos[i : i + tamano_bloque]
            contenido = "\n".join(f"{t.autor}: {t.texto}" for t in fragmento)
            bloques.append(
                BloqueMemoria(
                    id_bloque=f"bloque_{i // tamano_bloque}",
                    contenido=contenido,
                )
            )
        return bloques