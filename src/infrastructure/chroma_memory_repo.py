import chromadb
from src.domain.entities import BloqueMemoria
from src.domain.ports import MemoriaRepositoryPort


class ChromaMemoryRepository(MemoriaRepositoryPort):
    def __init__(self, db_path: str = "./memoria_db"):
        self._client = chromadb.PersistentClient(path=db_path)

    def _nombre_coleccion(self, id_eclon: str) -> str:
        limpio = "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in id_eclon.lower())
        return f"eclon_{limpio}"[:63]

    def guardar_bloques(self, id_eclon: str, bloques: list[BloqueMemoria]) -> None:
        if not bloques:
            return

        coleccion = self._client.get_or_create_collection(
            name=self._nombre_coleccion(id_eclon)
        )

        for i in range(0, len(bloques), 100):
            lote = bloques[i : i + 100]
            coleccion.upsert(
                ids=[b.id_bloque for b in lote],
                documents=[b.contenido for b in lote],
            )

    def buscar_relevantes(self, id_eclon: str, consulta: str, cantidad: int = 3) -> list[str]:
        coleccion = self._client.get_or_create_collection(
            name=self._nombre_coleccion(id_eclon)
        )

        total_docs = coleccion.count()
        if total_docs == 0:
            return []

        resultados = coleccion.query(
            query_texts=[consulta],
            n_results=min(cantidad, total_docs),
        )

        documentos = resultados.get("documents", [[]])
        return documentos[0] if documentos else []