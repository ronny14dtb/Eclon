import re
from src.domain.entities import Turno
from src.domain.ports import ChatParserPort


class WhatsAppChatParser(ChatParserPort):
    # Compatible con formatos estándar de exportación de WhatsApp en Android e iOS
    _PATRON_LINEA = re.compile(
        r"^\[?(\d{1,2}/\d{1,2}/\d{2,4}),?\s+\d{1,2}:\d{2}(?::\d{2})?(?:\s*[aApP]\.?\s*[mM]\.?)?\]?\s*-?\s*([^:]+):\s*(.+)$"
    )
    _MENSAJES_IGNORADOS = (
        "<Multimedia omitido>",
        "<Media omitted>",
        "Se eliminó este mensaje",
        "Eliminaste este mensaje",
        "This message was deleted",
        "imagen omitida",
        "audio omitido",
        "sticker omitido",
        "video omitido",
    )

    def parsear(self, ruta_archivo: str, nombre_objetivo: str) -> list[Turno]:
        turnos: list[Turno] = []
        objetivo_lower = nombre_objetivo.strip().lower()

        with open(ruta_archivo, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                linea_limpia = linea.strip()
                match = self._PATRON_LINEA.match(linea_limpia)
                if not match:
                    continue

                _, autor_raw, texto = match.groups()
                autor = autor_raw.strip()

                if any(ignorado in texto for ignorado in self._MENSAJES_IGNORADOS):
                    continue

                etiqueta = nombre_objetivo if autor.lower() == objetivo_lower else "Usuario"

                # Agrupamos mensajes seguidos de la misma persona para mantener el ritmo natural
                if turnos and turnos[-1].autor == etiqueta:
                    turnos[-1].texto += f"\n{texto}"
                else:
                    turnos.append(Turno(autor=etiqueta, texto=texto))

        return turnos

    def obtener_participantes(self, ruta_archivo: str) -> list[str]:
        participantes: set[str] = set()
        with open(ruta_archivo, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                match = self._PATRON_LINEA.match(linea.strip())
                if match:
                    _, autor_raw, texto = match.groups()
                    if any(ignorado in texto for ignorado in self._MENSAJES_IGNORADOS):
                        continue
                    participantes.add(autor_raw.strip())
        return sorted(participantes)