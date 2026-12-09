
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
- **Embeddings:** `gemini-embedding-2-preview`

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
| Jair Rodriguez| Agentes RAG y embeddings. |
| Carlos Franco | Algoritmos de rutas y optimización. |
| Javier Sancan | Agente multimodal, acciones y pruebas. |

---

## 📚 Decisiones de diseño *(completar con resultados reales)*

### Chunking
- **Normativa:** un chunk por sección numerada de cada `.txt`; metadata `archivo`, `seccion`, `titulo` (para citar la sección).
- **Lugares:** un chunk por ficha; se embebe Nombre + Categoría + Descripción; `lat`, `lon`, `horario`, `mascotas` van en la metadata.

### `top_k`
| top_k | Colección | Resultado observado |
|---|---|---|
| _por completar_ | | |
| _por completar_ | | |

### Prompts
- System prompt del orquestador: rol, tarea, formato, restricciones. _(enlazar al archivo)_
- Few Shot para convertir horarios de texto libre a JSON. _(enlazar al archivo)_

### Tokens, modelo y costo
_Por qué no se envían todas las fichas ni el grafo al LLM (cifras), justificación de `temperature=0` y costo estimado por conversación._

### Fallo de la búsqueda semántica
_Caso (nombre popular o error de escritura), qué pasó y cómo se mitigó._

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
