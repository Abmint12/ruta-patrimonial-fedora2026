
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

- Python 3.10 o superior.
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

Para usar Gemini, crea una clave en [Google AI Studio](https://aistudio.google.com/apikey) y guárdala en `GOOGLE_API_KEY` en el archivo `.env` de la raíz. Ambos agentes usan la misma clave. Primero comprueba el acceso a los dos modelos con una consulta breve a cada uno.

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
- System prompt del orquestador: rol, tarea, formato, restricciones. _(enlazar al archivo)_
- Few Shot para convertir horarios de texto libre a JSON. _(enlazar al archivo)_

### Modelo y costo
_Justificación del modelo y costo estimado por conversación._

---

## 🗺️ Algoritmo de rutas
Orienteering sobre el grafo peatonal: Dijkstra para la matriz de tiempos y selección/orden de visitas con restricciones (horarios, almuerzo 13:00–14:30, máx. 2 museos grandes seguidos, El Panecillo en taxi).

| Método | Interés total | Minutos usados | Tiempo de cómputo |
|---|---|---|---|
| Heurística voraz (interés/minuto) | | | |
| Fuerza bruta (8–10 mejores) | | | |

---

## 🧪 Pruebas y evaluación

Se realizarán pruebas para evaluar:

- Recuperación de información normativa.
- Relevancia de los lugares encontrados.
- Calidad de los embeddings y búsqueda semántica.
- Optimización de itinerarios según el tiempo disponible.
- Funcionamiento del agente multimodal.
- Validación y registro de itinerarios.
- Memoria conversacional y coordinación de agentes.
- Generación y visualización de mapas.

También se analizarán las limitaciones y los resultados de los algoritmos utilizados.

---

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
_Completar al final (horarios en texto libre, cobertura del grafo de 1,8 km, dependencia de la API de Gemini, etc.)._

---

## 🎥 Video de demostración
_Pegar aquí el enlace (máx. 10 min, con todos los integrantes)._

---

## 📌 Estado del proyecto

**En desarrollo.**

Este repositorio contiene la estructura inicial y los componentes que se implementarán progresivamente durante el desarrollo del proyecto.

---

**Equipo Fedora2026 – Ruta Patrimonial**  
Semillero IA NETLIFE
