import time
from google import genai
from google.genai import errors, types
from src.domain.entities import Mensaje
from src.domain.ports import IAProviderPort


class GeminiProvider(IAProviderPort):
    def __init__(self, api_key: str, model: str = "gemini-3.5-flash-lite"):
        self._client = genai.Client(api_key=api_key)
        self._model = model

    def generar_respuesta(
        self,
        system_prompt: str,
        mensaje_usuario: str,
        historial_corto: list[Mensaje],
        max_reintentos: int = 3,
    ) -> str:
        contenidos: list[types.Content] = []

        for msg in historial_corto:
            rol_gemini = "user" if msg.rol == "usuario" else "model"
            contenidos.append(
                types.Content(
                    role=rol_gemini,
                    parts=[types.Part.from_text(text=msg.texto)],
                )
            )

        contenidos.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=mensaje_usuario)],
            )
        )

        # Reintentos automáticos invisibles para errores temporales (503, 429)
        espera = 2
        for intento in range(1, max_reintentos + 1):
            try:
                respuesta = self._client.models.generate_content(
                    model=self._model,
                    contents=contenidos,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=0.85,
                    ),
                )
                return (respuesta.text or "").strip()

            except errors.ServerError:
                if intento == max_reintentos:
                    raise  # Si falló las 3 veces, se lo pasa a la interfaz
                time.sleep(espera)
                espera *= 2  # 2s -> 4s -> 8s

        return ""