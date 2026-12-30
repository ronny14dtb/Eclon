import os
from src.application.chatear_con_eclon import ChatearConEclonUseCase
from src.application.indexar_eclon import IndexarEclonUseCase
from src.domain.value_objects import PlanSuscripcion, TipoPlan
from src.infrastructure.chroma_memory_repo import ChromaMemoryRepository
from src.infrastructure.config import Config
from src.infrastructure.gemini_provider import GeminiProvider
from src.infrastructure.whatsapp_parser import WhatsAppChatParser


def main() -> None:
    Config.validar()

    parser = WhatsAppChatParser()
    memoria_repo = ChromaMemoryRepository(db_path=Config.CHROMA_DB_PATH)
    ia_provider = GeminiProvider(
        api_key=Config.GEMINI_API_KEY,
        model=Config.GEMINI_MODEL,
    )

    indexar_use_case = IndexarEclonUseCase(
        parser=parser,
        memoria_repo=memoria_repo,
    )
    chatear_use_case = ChatearConEclonUseCase(
        memoria_repo=memoria_repo,
        ia_provider=ia_provider,
    )

    ruta_chat = os.path.join("data", "chat.txt")
    if not os.path.exists(ruta_chat):
        print(f"❌ No se encontró '{ruta_chat}'. Coloca tu chat exportado allí.")
        return

    print("=== Bienvenido a Eclon (Modo Terminal) ===")

    participantes = parser.obtener_participantes(ruta_chat)
    if not participantes:
        print("❌ No se detectaron mensajes válidos en data/chat.txt.")
        return

    print("\nParticipantes detectados en el chat:")
    for idx, p in enumerate(participantes, start=1):
        print(f"  {idx}. {p}")

    while True:
        try:
            opcion = int(input("\n¿A qué número quieres clonar? ")) - 1
            if 0 <= opcion < len(participantes):
                autor_en_chat = participantes[opcion]
                break
            print(f"⚠️ Ingresa un número entre 1 y {len(participantes)}.")
        except ValueError:
            print("⚠️ Escribe solo el número.")

    nombre_del_eclon = input(
        f"¿Cómo quieres llamar a este Eclon? (Enter para dejar '{autor_en_chat}'): "
    ).strip()
    if not nombre_del_eclon:
        nombre_del_eclon = autor_en_chat

    id_eclon = nombre_del_eclon.lower().replace(" ", "_")
    plan = PlanSuscripcion.desde_tipo(TipoPlan.PRO)

    print(f"\n⏳ Indexando memoria de '{autor_en_chat}' como '{nombre_del_eclon}'...")
    try:
        eclon = indexar_use_case.ejecutar(
            id_eclon=id_eclon,
            ruta_archivo=ruta_chat,
            nombre_objetivo=autor_en_chat,
            plan=plan,
        )
        eclon.nombre_objetivo = nombre_del_eclon
    except ValueError as err:
        print(f"❌ Error al indexar: {err}")
        return

    print(
        f"✅ ¡Eclon '{eclon.nombre_objetivo}' listo! Escribe 'salir' para terminar.\n"
        + "-" * 55
    )

    while True:
        try:
            mensaje_usuario = input("Tú: ")
        except (KeyboardInterrupt, EOFError):
            print("\n👋 Cerrando Eclon.")
            break

        if mensaje_usuario.strip().lower() == "salir":
            print("👋 ¡Hasta luego!")
            break

        if not mensaje_usuario.strip():
            continue

        if mensaje_usuario.strip().lower().startswith("/estilo "):
            nueva_instruccion = mensaje_usuario.strip()[8:]
            eclon.descripcion_estilo = nueva_instruccion
            print(f"\n✨ Estilo de {eclon.nombre_objetivo} actualizado: '{nueva_instruccion}'\n")
            continue

        try:
            respuesta = chatear_use_case.ejecutar(
                eclon=eclon,
                mensaje_usuario=mensaje_usuario,
            )
            print()
            for linea in respuesta.splitlines():
                linea_limpia = linea.strip()
                if linea_limpia:
                    print(f"{eclon.nombre_objetivo}: {linea_limpia}")
            print()
        except Exception as err:
            print(f"   ⚠️ No se pudo enviar ({err})")
            if input("   (r para reintentar, cualquier otra tecla para cancelar) > ").strip().lower() == "r":
                try:
                    respuesta = chatear_use_case.ejecutar(
                        eclon=eclon,
                        mensaje_usuario=mensaje_usuario,
                    )
                    print()
                    for linea in respuesta.splitlines():
                        linea_limpia = linea.strip()
                        if linea_limpia:
                            print(f"{eclon.nombre_objetivo}: {linea_limpia}")
                    print()
                except Exception:
                    print("   ❌ Sigue sin responder. Intenta en un momento.\n")
        

if __name__ == "__main__":
    main()