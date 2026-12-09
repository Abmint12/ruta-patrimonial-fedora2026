"""Orquestador. main.py espera `crear_agente()` que devuelva un agente con memoria.

    from langchain.agents import create_agent
    from langgraph.checkpoint.memory import InMemorySaver
"""


def crear_agente():
    """create_agent(model=llm, tools=[normativa, lugares, planificar_itinerario,
    multimodal, registrar_itinerario], system_prompt=..., checkpointer=InMemorySaver())
    System prompt: rol (guía quiteño), tarea, formato y restricciones."""
    raise NotImplementedError
