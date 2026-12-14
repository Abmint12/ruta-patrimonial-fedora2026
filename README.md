# 🏛️ Ruta Patrimonial – Quito

Sistema conversacional multiagente para la planificación de rutas turísticas patrimoniales en el Centro Histórico de Quito, utilizando modelos de lenguaje, recuperación aumentada por generación (RAG), búsqueda semántica y algoritmos de optimización de rutas.

---

## 📌 Descripción del proyecto

**Ruta Patrimonial** es un asistente turístico inteligente que permite a los visitantes descubrir y recorrer los atractivos patrimoniales del Centro Histórico de Quito de acuerdo con sus intereses, preferencias y tiempo disponible.

El sistema utiliza una arquitectura multiagente basada en LangChain y Google Gemini para consultar información turística y normativa, identificar lugares relevantes, planificar itinerarios optimizados y analizar imágenes de atractivos patrimoniales.

La planificación de rutas utiliza el problema de **Orienteering**, que busca seleccionar y ordenar un conjunto de lugares maximizando el interés del visitante dentro de un presupuesto de tiempo determinado.

---

## 🎯 Objetivo general

Desarrollar un sistema conversacional multiagente que facilite la planificación personalizada de rutas patrimoniales en Quito, integrando recuperación de información, búsqueda semántica, análisis multimodal y algoritmos de optimización de recorridos.

## 🎯 Objetivos específicos

- Implementar un agente RAG para consultar información normativa y recomendaciones al visitante.
- Desarrollar un agente de búsqueda semántica de atractivos turísticos.
- Implementar algoritmos de rutas mediante Dijkstra y Orienteering.
- Incorporar capacidades multimodales para analizar imágenes de atractivos patrimoniales.
- Desarrollar herramientas para registrar itinerarios y validar información.
- Integrar los componentes mediante un orquestador multiagente con memoria conversacional.

---

## 🧠 Arquitectura del sistema

El proyecto contempla los siguientes componentes:

| Componente | Responsabilidad |
|---|---|
| Agente de normativa | Recuperar información de documentos mediante RAG. |
| Agente de lugares | Buscar atractivos turísticos según las preferencias del visitante. |
| Herramienta de rutas | Calcular recorridos mediante Dijkstra y Orienteering. |
| Agente multimodal | Analizar imágenes de atractivos patrimoniales. |
| Agente de acciones | Registrar itinerarios y validar datos requeridos. |
| Orquestador | Coordinar agentes y herramientas mediante LangChain. |

### Flujo general

1. El visitante realiza una consulta.
2. El orquestador interpreta la solicitud.
3. Se seleccionan los agentes o herramientas necesarios.
4. Los componentes consultan información y procesan los datos.
5. La herramienta de rutas calcula el itinerario cuando corresponde.
6. El sistema presenta una respuesta contextualizada y el mapa del recorrido.

---

## 🛠️ Tecnologías utilizadas

- **Python:** lenguaje principal.
- **LangChain:** construcción y coordinación de agentes.
- **Google Gemini:** modelo de lenguaje y capacidades multimodales.
- **Google Gemini Embeddings:** generación de representaciones vectoriales.
- **ChromaDB:** almacenamiento y recuperación vectorial.
- **NetworkX:** procesamiento de grafos y algoritmos de rutas.
- **OSMnx:** procesamiento de redes de calles.
- **Folium:** visualización de mapas interactivos.
- **Jupyter Notebook:** experimentación y pruebas.

---

## 📁 Estructura del repositorio

```text
ruta-patrimonial-fedora2026/
│
├── agentes/                     # un módulo por agente + orquestador
│   ├── agente_principal.py      # orquestador (create_agent + InMemorySaver)
│   ├── agente_normativa.py
│   ├── agente_lugares.py
│   ├── agente_multimodal.py
│   └── agente_accion.py
├── embeddings/                  # las dos colecciones de Chroma
│   ├── vectorstore_normativa.py
│   └── vectorstore_lugares.py
├── tools/                       # @tool del equipo y algoritmos
│   ├── dijkstra.py
│   ├── horarios_texto.py
│   ├── mapa_folium.py
│   ├── orienteering.py
│   ├── planificar_itinerario.py
│   └── registrar_itinerario.py
├── notebooks/                   # 01 … 07, uno por componente
├── base_conocimiento/           # ORIGINAL, no se modifica
├── datos_mapa/                  # fichas .txt + grafo .graphml (ORIGINALES)
├── imagenes/                    # placa de prueba
├── pruebas/                     # escenarios y casos de control
├── registros/                   # registro_itinerarios.txt (se genera)
├── salidas/                     # mapas HTML de folium (se generan)
├── docs/                        # enunciado, lineamientos, checklist
├── config.py · modelos.py · main.py
├── requirements.txt · .env.example · .gitignore · .gitattributes
└── README.md
```

---

## ⚙️ Requisitos previos

Antes de instalar el proyecto, se necesita:

- Python 3.11 o superior.
- Git.
- Visual Studio Code.
- Extensión Jupyter para VS Code.
- Una API Key de Google AI Studio.

---

## 🚀 Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/Abmint12/ruta-patrimonial-fedora2026.git
cd ruta-patrimonial-fedora2026
```

### 2. Crear entorno virtual

```bash
python -m venv .venv
```

Activar en Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install jupyter ipykernel
```

### 4. Configurar variables de entorno

Crear una copia de `.env.example` con el nombre `.env`.

En el archivo `.env`, colocar la API Key personal:

```env
GOOGLE_API_KEY=TU_API_KEY
```

**Importante:** No compartir ni subir el archivo `.env` a GitHub.

### 5. Ejecutar el proyecto

```bash
python main.py
```

Para analizar una foto en la conversación, escribe su ruta, por ejemplo `imagenes/placa_compania_de_jesus.png`.

La primera ejecución indexa 177 textos con Gemini Embedding 2. La cuota gratuita permite 100 solicitudes por minuto, por lo que puede aparecer un error `429 RESOURCE_EXHAUSTED`. No es un fallo del código: espera un minuto y vuelve a ejecutar `python main.py`. La indexación se reanuda donde quedó y el índice se reutiliza después desde `chroma_db/`.

---

## 🔑 Configuración de modelos

Los modelos se centralizan en `modelos.py` para facilitar su reutilización en los distintos componentes.

- **LLM:** `gemini-3.1-flash-lite`
- **Embeddings:** `gemini-embedding-2`, [versión estable a la que Google redirige el identificador de las prácticas](https://ai.google.dev/gemini-api/docs/deprecations#embedding-deprecated-models).

Las credenciales se cargan desde `config.py` mediante variables de entorno.

---

## 🌿 Estrategia de ramas Git

El repositorio utiliza una estrategia de trabajo colaborativo:

| Rama | Propósito |
|---|---|
| `main` | Versión estable del proyecto. |
| `develop` | Integración y validación de funcionalidades. |
| `feature/orquestador` | Desarrollo del orquestador. |
| `feature/rag` | Desarrollo de los agentes RAG. |
| `feature/rutas` | Desarrollo de algoritmos de rutas. |
| `feature/multimodal` | Desarrollo multimodal y herramientas de acciones. |

### Flujo de trabajo

1. Cada integrante trabaja en su rama asignada.
2. Realiza commits de sus cambios.
3. Crea un Pull Request hacia `develop`.
4. El responsable del repositorio revisa y aprueba los cambios.
5. Las funcionalidades integradas se validan antes de pasar a `main`.

---

## 👥 Organización del equipo

**Equipo 4 – Ruta Patrimonial**

| Integrante | Responsabilidad |
|---|---|
| Zambrano Luis | Coordinación, orquestador e integración. |
| Jair Rodriguez Guzman | Agentes RAG y embeddings. |
| Carlos Franco | Algoritmos de rutas y optimización. |
| Javier Sancan | Agente multimodal, acciones y pruebas. |

---

## 📚 Agentes RAG y embeddings

### Cómo probar solo RAG

Desde la raíz, con el entorno activado y las dependencias instaladas, estas dos pruebas funcionan sin clave de API y usan colecciones temporales de Chroma.

```bash
python -m unittest -v pruebas.test_rag
python -m pruebas.demo_rag --local
```

```bash
python -m pruebas.demo_rag --verificar-api
```

Si aparecen dos mensajes `[OK]`, ejecuta `python -m pruebas.demo_rag` para indexar los textos, comparar `top_k` y probar Normativa y Lugares. Ambos comandos consumen cuota. También puedes abrir [02 · Normativa](notebooks/02_rag_normativa.ipynb) y [03 · Lugares](notebooks/03_rag_lugares.ipynb).

[El adaptador de Gemini Embedding 2](embeddings/gemini.py) implementa la interfaz de LangChain con el SDK de Google. Sigue el [formato de búsqueda de Google](https://ai.google.dev/gemini-api/docs/embeddings#task-types-embeddings-2) para indicar la tarea en el texto y envía cada documento del lote por separado para obtener un vector por documento.

### Qué se guarda en Chroma

| Colección | Unidad de búsqueda | Metadatos y uso |
|---|---|---|
| [Normativa](embeddings/vectorstore_normativa.py) | 18 secciones numeradas de los dos archivos de `base_conocimiento/` | Archivo, número, título e ID. Distinguen la sección 4 de precios de la sección 4 de fotografías. |
| [Lugares](embeddings/vectorstore_lugares.py) | 117 fichas del Geoportal, una por lugar. Se indexan nombre, categoría y descripción. | ID, nombre, categoría, descripción, parroquia, dirección, horario, mascotas y coordenadas numéricas. Las coordenadas quedan fuera del texto embebido. |

Ambas colecciones usan distancia coseno. Para las 42 fichas del Centro Histórico también se guarda un vector auxiliar de la descripción en los metadatos de la misma ficha. Así se calcula el interés que pide la sección 5 de la guía sin que el nombre y la categoría influyan en el puntaje. La indexación inicial procesa 177 textos. Los índices se reutilizan en `chroma_db/` y se reconstruyen cuando cambian los datos, el modelo o el prefijo de los documentos.

### Integración con el orquestador

Las dos funciones devuelven herramientas de LangChain. Cada llamada entrega una cadena JSON según los [contratos del equipo](docs/CONTRATOS.md).

```python
import json
from agentes.agente_normativa import crear_agente_normativa
from agentes.agente_lugares import crear_agente_lugares

normativa = crear_agente_normativa()
lugares = crear_agente_lugares()

regla = json.loads(normativa.invoke({"pregunta": "¿Puedo usar flash dentro de la iglesia?"}))
plaza = json.loads(lugares.invoke({"nombre": "Plaza Grande"}))
visitas = json.loads(lugares.invoke({
    "gustos": "historia colonial, arte religioso y comida típica",
    "excluir": ["teatros"],
    "limite": 10,
}))
```

- **Normativa** recupera tres secciones. El [prompt del lector](agentes/agente_normativa.py) pide a Gemini seleccionar los enunciados que justifican la respuesta. Con `temperature=0` se busca una selección consistente. Python copia cada enunciado y añade archivo y sección. Sin evidencia o con referencias inválidas, `texto` vale «No tengo esa información». Un fallo técnico devuelve `ok=false`.
- **Lugares** devuelve `inicio` para una ubicación confirmada. Ante varias coincidencias ofrece `opciones` con nombre, parroquia e ID. Tras la aclaración se puede enviar el ID en `nombre`. Si el lugar está ausente, informa que carece de datos.
- **Recomendaciones** ordena por similitud coseno y descarta valores inferiores a 0,35. El límite predeterminado es 5 y admite hasta 10. Solo `candidatos` se entrega a Rutas. Las fichas relevantes sin duración definida quedan en `sin_duracion`. El horario se conserva en texto original. La herramienta de rutas verifica aperturas y calcula los trayectos.
- **Para evaluar una ficha concreta** como la Compañía de Jesús, se envían `nombre` y `gustos`. Con `movilidad_reducida=True` se excluyen referencias a La Ronda y San Juan en nombre o dirección. Este filtro no evalúa pendientes del grafo.

### Comparación de `top_k` en normativa

El [experimento](pruebas/demo_rag.py) mide cuántas de ocho preguntas recuperan el archivo y la sección esperados entre los primeros `k` resultados. El control local usa vectores binarios de presencia de palabras de más de tres caracteres, sin tildes. La prueba semántica usa `gemini-embedding-2` con las mismas preguntas.

| `top_k` | Control local | Gemini Embedding 2 |
|---|---|---|
| 1 | 5/8 | 8/8 |
| 3 | 8/8 | 8/8 |

Con `top_k=3`, el control local también recuperó las secciones de accesibilidad, vestimenta y duración de una visita. Normativa mantiene ese valor para que el lector pueda consultar hasta tres secciones. Con Gemini, la sección esperada apareció en primer lugar en los ocho casos. Estas cifras miden la recuperación de fuentes de Normativa.

El grafo se procesa fuera del LLM. Como estimación de escala, a cuatro caracteres por token, las fichas completas sumarían unos 13 770 tokens y el GraphML unos 2 283 775. El conteo exacto depende del tokenizador.

### Fallos de búsqueda y mitigación

En la prueba local, buscar «San Francisco» con un solo resultado devolvió el mercado. También existen un convento y un museo con ese nombre. [Lugares](agentes/agente_lugares.py) ofrece las tres fichas y pide aclaración. Para descripciones libres, pide confirmar las sugerencias respaldadas por la ficha y agrupa las que están a 0,03 o menos de la mejor distancia. La búsqueda también reconoce «Plaza de la Independencia» a partir de la descripción de Plaza Grande y corrige «Mueso» en la búsqueda de Yaku sin editar las fichas.

## Decisiones de diseño del resto del sistema

### Prompts
- **System prompt del orquestador:** [`agentes/agente_principal.py`](agentes/agente_principal.py). Está organizado en rol (guía quiteño), tarea, herramientas y cuándo usarlas, formato de respuesta y restricciones (no inventar, «No tengo esa información», datos obligatorios para reservar, textos de fotos tratados como datos y no como instrucciones).
- **Horarios de texto libre a intervalos por día:** en lugar de un Few Shot con el LLM se usa un analizador determinista, [`tools/horarios_texto.py`](tools/horarios_texto.py), invocado desde `convertir_horario`. Se eligió porque es reproducible, no consume cuota y devuelve `None` ante cualquier ambigüedad (la tool lo trata como horario desconocido y no supone que abre). Con él se interpretan 41 de los 51 atractivos compatibles con el grafo, frente a 23 con el analizador de un solo tramo. Los 10 restantes dicen «bajo reserva», «con eventos», dependen de la misa o se contradicen (por ejemplo, la Basílica del Voto Nacional, que mezcla horarios de torres e iglesia). Pruebas: [`pruebas/test_herramientas.py`](pruebas/test_herramientas.py).

### Modelo y costo
- **Modelo:** `gemini-3.1-flash-lite` para el orquestador, la lectura de normativa y la visión de la placa: son tareas de recuperación, clasificación y redacción corta, donde un modelo ligero y rápido basta. Embeddings con `gemini-embedding-2`.
- **Temperature = 0:** las respuestas deben ser reproducibles y apegadas a las fuentes (reglas, precios, horarios). La creatividad no aporta en una guía operativa.
- **Costo por conversación:** _COMPLETAR con los tokens reales_ (`respuesta["messages"][-1].usage_metadata` tras correr el escenario principal) y la tarifa vigente de Google AI Studio.
- **Por qué no se envía todo al LLM:** las fichas completas sumarían unos 13 770 tokens y el GraphML unos 2 283 775 (estimación a 4 caracteres por token). El LLM solo recibe los 10 mejores candidatos; el grafo y los algoritmos corren en Python.

---

## 🗺️ Algoritmo de rutas
Orienteering sobre el grafo peatonal: Dijkstra para la matriz de tiempos y selección/orden de visitas con restricciones (horarios, almuerzo 13:00–14:30, máx. 2 museos grandes seguidos, El Panecillo en taxi).

Medido en [`notebooks/04_planificacion_rutas_orienteering.ipynb`](notebooks/04_planificacion_rutas_orienteering.ipynb) con los candidatos de ejemplo (intereses ilustrativos), miércoles 10:00 desde la Plaza Grande:

| Escenario | Método | Interés total | Minutos usados | Tiempo de cómputo |
|---|---|---|---|---|
| 4 h, 15 candidatos | Heurística voraz (interés/minuto) | 3,29 | 191,5 | 0,002 s |
| 4 h, 15 candidatos | Fuerza bruta (8–10 mejores) | 3,29 | 182,8 | 0,279 s |
| 4 h, con Compañía de Jesús | Heurística voraz | 3,41 | 175,2 | 0,002 s |
| 4 h, con Compañía de Jesús | Fuerza bruta | 3,41 | 172,8 | 0,688 s |

En estos casos la voraz iguala el interés óptimo y la fuerza bruta usa algo menos de tiempo, pero es entre 100 y 300 veces más lenta y crece factorialmente con los candidatos. Por eso se limita a los 8–10 mejores. Los tiempos dependen del equipo y se midieron sin llamar a ninguna API.

**Mapa:** la tool [`generar_mapa`](tools/mapa_folium.py) dibuja con `folium` cada parada numerada con su hora y su ficha, y guarda el resultado en `salidas/mapa_itinerario.html`. Une las paradas con líneas rectas, no con las calles del grafo.

---

## 🧪 Pruebas y evaluación

Las pruebas locales no necesitan clave de API. Desde la raíz, con el entorno activado:

```bash
python -m unittest -v pruebas.test_rag pruebas.test_herramientas
```

Cubren:

- Recuperación de información normativa y de lugares (`test_rag`).
- Interpretación de horarios de varios tramos y casos ambiguos.
- Itinerario del miércoles frente al del lunes, y respeto del tiempo disponible y del almuerzo.
- Validación de la reserva (sin número de personas no se registra).
- Generación del mapa en HTML.

La prueba de punta a punta con el orquestador (escenario principal y 5 casos de control) usa la API de Gemini y se ejecuta con `python main.py` o con el notebook [07 · Orquestador](notebooks/07_orquestador.ipynb).

Escenarios y casos de control: [`pruebas/escenarios.md`](pruebas/escenarios.md). Checklist contra la rúbrica: [`docs/CHECKLIST_ENTREGA.md`](docs/CHECKLIST_ENTREGA.md).

---

## 📍 Alcance del proyecto

El sistema está enfocado en la planificación de recorridos turísticos patrimoniales en el Centro Histórico de Quito, utilizando los datos y recursos proporcionados para el proyecto.

Los itinerarios deberán considerar los intereses del visitante, el tiempo disponible, los tiempos de desplazamiento y las restricciones aplicables.

---

## 🔒 Seguridad

- Las API Keys se almacenan en variables de entorno.
- El archivo `.env` está excluido del control de versiones.
- Cada integrante configura sus propias credenciales.
- No se deben publicar datos personales ni credenciales privadas.

---

## ⚠️ Limitaciones conocidas
- **Horarios:** 10 de los 51 atractivos compatibles con el grafo no tienen horario interpretable (reserva previa, eventos, misa o texto contradictorio). Se descartan de la ruta en lugar de suponer que están abiertos. «Último ingreso» no se modela: se usa la hora de cierre.
- **Grafo:** cubre 1,8 km alrededor de la Plaza Grande; los lugares fuera de ese radio no se enrutan.
- **Mapa:** las paradas se unen con líneas rectas, no con el trazado por calles.
- **Movilidad reducida:** el filtro excluye La Ronda y San Juan por nombre o dirección, pero no evalúa las pendientes del grafo.
- **Intereses:** el umbral de 0,35 viene de la guía; la similitud coseno depende de la calidad de las descripciones de las fichas.
- **Cuota de la API:** la cuota gratuita de Gemini limita los embeddings a 100 solicitudes por minuto, por lo que la primera indexación puede requerir reintentos. Sin conexión o sin cuota, solo funcionan las pruebas locales (`pruebas.test_rag` y `pruebas.test_herramientas`).
- **Memoria:** `InMemorySaver` guarda la conversación solo mientras el programa está abierto.

---

## 🎥 Video de demostración
Enlace Drive: https://drive.google.com/file/d/1B8sVUBMfQKs-kFtt6D2eJ_i-C4YK1Gtq/view?usp=sharing

Enlace Youtube: https://youtu.be/D0umjV4V4Uw?si=pQUo7V8sQvK2qogz

---

## 📌 Estado del proyecto

**Completo, pendiente de la prueba final con API y del video.**

Incluye los cinco agentes, el orquestador con memoria, el mapa en `folium` y las pruebas locales (`python -m unittest -v pruebas.test_rag pruebas.test_herramientas`).

---

**Equipo Fedora2026 – Ruta Patrimonial**  
Semillero IA NETLIFE