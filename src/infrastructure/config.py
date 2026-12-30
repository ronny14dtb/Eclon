import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    CHROMA_DB_PATH: str = os.getenv("CHROMA_DB_PATH", "./memoria_db")
    

    @classmethod
    def validar(cls) -> None:
        if not cls.GEMINI_API_KEY:
            raise ValueError(
                "Falta GEMINI_API_KEY en el archivo .env. "
                "Crea un archivo .env en la raíz con: GEMINI_API_KEY=tu_clave"
            )