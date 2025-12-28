import os
import google.generativeai as genai

# ==========================================
# CONFIGURACIÓN E INICIALIZACIÓN
# ==========================================

# Obtiene las claves de API y el prompt del usuario desde las variables de entorno.
# Estas variables son inyectadas normalmente por el flujo de trabajo de GitHub Actions.
api_key = os.getenv("GEMINI_API_KEY")
user_prompt = os.getenv("USER_PROMPT")

# Verificación de seguridad: Asegura que la API Key exista antes de continuar.
if not api_key:
    print("Error: No se encontró la GEMINI_API_KEY")
    exit(1) # Sale con código de error 1 para indicar fallo.

# Configura la librería de Google Generative AI con la clave proporcionada.
genai.configure(api_key=api_key)

# Inicializa el modelo específico que vamos a usar.
# 'gemini-1.5-pro-latest' es un modelo potente adecuado para tareas de codificación complejas.
# Nota: Ajusta el nombre del modelo según la disponibilidad actual.
model = genai.GenerativeModel('gemini-3-pro-preview')

# ==========================================
# CONSTANTES Y FILTROS
# ==========================================

# Directorios que serán ignorados al escanear el proyecto para evitar ruido en el contexto.
IGNORED_DIRS = {'.git', '.github', 'node_modules', '__pycache__', 'venv', 'dist', 'build', 'coverage', '.idea', '.vscode'}

# Archivos específicos que no se deben leer ni enviar al modelo.
IGNORED_FILES = {'package-lock.json', 'yarn.lock', 'pnpm-lock.yaml', 'gemini_modifier.py'}

# ==========================================
# FUNCIONES AUXILIARES
# ==========================================

def get_all_files(root_dir):
    """
    Recorre recursivamente el directorio raíz para encontrar todos los archivos relevantes.
    Filtra directorios y archivos ignorados o binarios.
    """
    file_list = []
    # os.walk genera los nombres de archivos en un árbol de directorios
    for root, dirs, files in os.walk(root_dir):
        # Modifica la lista 'dirs' in-place para que os.walk no entre en carpetas ignoradas
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
        
        for file in files:
            # Salta archivos explícitamente ignorados
            if file in IGNORED_FILES:
                continue
            
            # Salta archivos que parecen binarios o no textuales basándose en su extensión
            if file.endswith(('.png', '.jpg', '.jpeg', '.gif', '.ico', '.pdf', '.exe', '.dll', '.bin', '.zip', '.tar', '.gz')):
                continue
                
            full_path = os.path.join(root, file)
            
            # Calcula la ruta relativa desde la raíz del proyecto (útil para el contexto del LLM)
            rel_path = os.path.relpath(full_path, root_dir)
            file_list.append(rel_path)
    return file_list

def read_file_content(file_path):
    """
    Intenta leer el contenido de un archivo como texto UTF-8.
    Retorna None si falla (por ejemplo, si es un archivo binario no detectado antes).
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception:
        return None # Ignora archivos que no se pueden leer como texto

def write_file(root, rel_path, content):
    """
    Escribe contenido en un archivo, creando los directorios necesarios si no existen.
    
    Args:
        root: Directorio raíz del proyecto.
        rel_path: Ruta relativa del archivo a escribir.
        content: El contenido de texto a escribir.
    """
    full_path = os.path.join(root, rel_path)
    # Crea la estructura de carpetas si no existe (ej. src/components/...)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    
    with open(full_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Escrito: {full_path}")

# ==========================================
# LÓGICA PRINCIPAL
# ==========================================

def modify_project():
    # 1. Determinar el alcance del proyecto
    # Usamos el directorio actual como raíz
    project_root = "."
    print(f"Modo proyecto completo: {project_root}")
    
    # Obtiene la lista de todos los archivos válidos del proyecto
    files_to_process = get_all_files(project_root)
    print(f"Archivos encontrados para contexto: {len(files_to_process)}")

    # 2. Construir el contexto (Context Window)
    # Concadena el contenido de todos los archivos para que el modelo entienda el proyecto completo.
    codebase_context = ""
    for rel_path in files_to_process:
        full_path = os.path.join(project_root, rel_path) if project_root != "." else rel_path
        content = read_file_content(full_path)
        if content is not None:
            # Añade marcadores claros de inicio y fin para cada archivo
            codebase_context += f"\n--- START OF FILE: {rel_path} ---\n"
            codebase_context += content
            codebase_context += f"\n--- END OF FILE: {rel_path} ---\n"

    # 3. Construir el Prompt (Instrucción al Modelo)
    # Define la "personalidad" del modelo y las reglas estrictas de formato de salida.
    full_prompt = f"""
    Actúa como un Ingeniero de Software Senior y Arquitecto de Soluciones.
    Tu tarea es modificar el código del proyecto basándote en una instrucción del usuario.
    
    INSTRUCCIONES:
    1. Analiza el código proporcionado (CONTEXTO) y la instrucción del usuario.
    2. Realiza los cambios necesarios. PUEDES modificar múltiples archivos, crear nuevos archivos o eliminar código obsoleto.
    3. Devuelve ÚNICAMENTE los archivos que han sido modificados o creados.
    4. Usa ESTRICTAMENTE el siguiente formato para devolver el código:

    <<<< FILE: path/to/file.ext >>>>
    contenido del archivo...
    <<<< END FILE >>>>

    <<<< FILE: another/file.js >>>>
    contenido...
    <<<< END FILE >>>>

    REGLAS:
    - NO incluyas texto fuera de los bloques de archivo (ni saludos, ni explicaciones).
    - El path debe ser relativo a la raíz del proyecto.
    - Mantén el estilo de código existente.
    - Si creas un archivo nuevo, usa el mismo formato.
    
    CONTEXTO (CÓDIGO BASE):
    {codebase_context}

    INSTRUCCIÓN DEL USUARIO:
    {user_prompt}
    """

    # 4. Llamada a Gemini
    print("Enviando petición a Gemini...")
    try:
        # Genera la respuesta usando el modelo configurado
        response = model.generate_content(full_prompt)
        response_text = response.text
    except Exception as e:
        print(f"Error llamando a Gemini: {e}")
        exit(1)

    # 5. Procesar y escribir la respuesta (Parsing)
    print("Procesando respuesta de Gemini...")
    
    # Limpieza básica: Elimina bloques markdown (```) si el modelo los añade por error
    lines = response_text.split('\n')
    if lines and lines[0].strip().startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].strip() == "```":
        lines = lines[:-1]

    current_file = None
    current_content = []
    
    # Itera línea por línea para extraer los bloques de archivo
    for line in lines:
        stripped_line = line.strip()
        
        # Detecta inicio de un archivo
        if stripped_line.startswith("<<<< FILE:") and stripped_line.endswith(">>>>"):
            # Si ya estábamos leyendo un archivo, guárdalo antes de empezar el nuevo
            if current_file:
                write_file(project_root, current_file, "\n".join(current_content))
                current_content = []
            
            # Extrae el nombre del archivo del marcador (ej. ruta/archivo.ext)
            current_file = stripped_line[10:-4].strip()
            print(f"Detectado cambio para: {current_file}")
            
        # Detecta fin de un archivo
        elif stripped_line == "<<<< END FILE >>>>":
            if current_file:
                write_file(project_root, current_file, "\n".join(current_content))
                current_file = None
                current_content = []
        else:
            # Acumula el contenido si estamos dentro de un bloque de archivo
            if current_file is not None:
                current_content.append(line)
    
    # Maneja el último archivo si el modelo olvidó cerrar el bloque (seguridad)
    if current_file and current_content:
        write_file(project_root, current_file, "\n".join(current_content))

    print("Proceso completado.")

if __name__ == "__main__":
    modify_project()