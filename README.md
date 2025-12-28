# 🤖 Gemini Automata - GitHub Automation Experiment 🚀

[English](#english) | [Español](#español)

---

<a name="english"></a>
## 🌐 English

### Project Overview
This repository is an experimental environment designed to explore the integration of **Google Gemini AI** with **GitHub Actions**. It focuses on automating repetitive development tasks like code generation, refactoring, and TypeScript optimization using Large Language Models (LLMs).

### 🛠 GitHub Actions (Deep Dive)

#### 1. Gemini Frontend Modifier (`ai-coder.yml`)
This workflow allows for dynamic code modification based on natural language instructions.
- **Trigger**: 
  - Manually via `workflow_dispatch` with a custom prompt.
  - Automatically on `push` to `master` if the commit message starts with `gemini:`.
- **Workflow**:
  1. Sets up Python and installs `google-generativeai`.
  2. Executes a Python script that communicates with Gemini using the provided prompt.
  3. Creates a new branch and opens a **Pull Request** with the generated changes.

#### 2. Gemini TS Optimizer (`optimize-ts.yml`)
An automated assistant that ensures high-quality TypeScript code.
- **Trigger**: 
  - On every `push` to `master` that modifies `.ts` or `.tsx` files.
- **Workflow**:
  1. Identifies modified TypeScript files.
  2. Sends the code to Gemini for optimization (readability, performance, best practices).
  3. Commits the improvements directly to the branch (skipping CI to avoid loops).

### 🚀 Getting Started

#### Prerequisites
- A Google Gemini API Key.
- A GitHub Personal Access Token (PAT) with `repo` permissions (stored as `MY_GITHUB_TOKEN`).

#### Secrets Configuration
Ensure the following secrets are set in your repository:
- `GEMINI_API_KEY`: Your Google AI API key.
- `MY_GITHUB_TOKEN`: Your GitHub PAT.

#### Local Development
```bash
npm install
npm run lint      # Check for code issues
npm run format    # Auto-format code
npm run type-check # Run TypeScript compiler check
```

---

<a name="español"></a>
## 🇪🇸 Español

### Descripción del Proyecto
Este repositorio es un entorno experimental diseñado para explorar la integración de **Google Gemini AI** con **GitHub Actions**. Se centra en la automatización de tareas de desarrollo repetitivas como la generación de código, la refactorización y la optimización de TypeScript utilizando modelos de lenguaje de gran tamaño (LLMs).

### 🛠 GitHub Actions (En Profundidad)

#### 1. Gemini Frontend Modifier (`ai-coder.yml`)
Este flujo de trabajo permite la modificación dinámica del código basada en instrucciones en lenguaje natural.
- **Disparador**: 
  - Manualmente mediante `workflow_dispatch` con un prompt personalizado.
  - Automáticamente en cada `push` a `master` si el mensaje de commit comienza con `gemini:`.
- **Funcionamiento**:
  1. Configura Python e instala `google-generativeai`.
  2. Ejecuta un script de Python que se comunica con Gemini usando el prompt proporcionado.
  3. Crea una nueva rama y abre un **Pull Request** con los cambios generados.

#### 2. Gemini TS Optimizer (`optimize-ts.yml`)
Un asistente automatizado que garantiza código TypeScript de alta calidad.
- **Disparador**: 
  - En cada `push` a `master` que modifique archivos `.ts` o `.tsx`.
- **Funcionamiento**:
  1. Identifica los archivos TypeScript modificados.
  2. Envía el código a Gemini para su optimización (legibilidad, rendimiento, mejores prácticas).
  3. Sube las mejoras directamente a la rama (saltando el CI para evitar bucles).

### 🚀 Primeros Pasos

#### Requisitos Previos
- Una API Key de Google Gemini.
- Un Token de Acceso Personal (PAT) de GitHub con permisos de `repo` (guardado como `MY_GITHUB_TOKEN`).

#### Configuración de Secretos
Asegúrate de configurar los siguientes secretos en tu repositorio:
- `GEMINI_API_KEY`: Tu clave de la API de Google AI.
- `MY_GITHUB_TOKEN`: Tu PAT de GitHub.

#### Desarrollo Local
```bash
npm install
npm run lint        # Buscar problemas en el código
npm run format      # Formatear código automáticamente
npm run type-check   # Ejecutar comprobación del compilador TypeScript
```

---

### 👤 Author / Autor
**Ivan Hernandez** - [GitHub Profile](https://github.com/ivanheral)
