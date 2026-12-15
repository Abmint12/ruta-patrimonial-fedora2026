"""
Proyecto: Ruta Patrimonial – Quito
Equipo: Fedora 2026

Archivo principal de ejecución del sistema multiagente.
"""

from agentes.utilidades import extraer_texto
from config import GOOGLE_API_KEY
from tools.sesion import MENSAJES_TURISTA


def verificar_configuracion():
    """Verifica que la configuración del proyecto esté disponible."""
    if not GOOGLE_API_KEY:
        raise ValueError(
            "No se encontró GOOGLE_API_KEY. Revisa el archivo .env"
        )

    print("Configuración cargada correctamente.")


def iniciar_sistema():
    """Inicializa y ejecuta el sistema Ruta Patrimonial."""

    print("=" * 55)
    print("       SISTEMA RUTA PATRIMONIAL - QUITO")
    print("=" * 55)

    verificar_configuracion()

    try:
        from agentes.agente_principal import crear_agente

        agente = crear_agente()

        print("\nSistema multiagente iniciado.")
        print("Escribe 'salir' para finalizar.")
        print("Para analizar una foto, escribe su ruta: imagenes/placa_compania_de_jesus.png\n")

        thread_id = "visitante_001"

        while True:
            pregunta = input("Visitante: ").strip()

            if pregunta.lower() in ["salir", "exit", "quit"]:
                print("Gracias por utilizar Ruta Patrimonial.")
                break

            if not pregunta:
                continue

            # Lo que escribe el turista lo guarda el código, no el LLM (control de la reserva).
            MENSAJES_TURISTA.append(pregunta)

            try:
                respuesta = agente.invoke(
                    {"messages": [{"role": "user", "content": pregunta}]},
                    config={
                        "configurable": {
                            "thread_id": thread_id
                        }
                    }
                )

                # Depuración: qué herramientas llamó el agente en este turno.
                for m in respuesta["messages"]:
                    for llamada in getattr(m, "tool_calls", None) or []:
                        print(f"   [herramienta] {llamada['name']}")

                mensaje = respuesta["messages"][-1]
                print(f"\nRuta Patrimonial: {extraer_texto(mensaje.content)}\n")

            except Exception as error:
                print(f"\nError al procesar la consulta: {error}\n")

    except NotImplementedError:
        print("\nEl orquestador todavía no está implementado.")


if __name__ == "__main__":
    iniciar_sistema()