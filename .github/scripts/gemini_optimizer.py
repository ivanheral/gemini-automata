import os
import subprocess
import google.generativeai as genai

# ==========================================
# CONFIGURACIÓN
# ==========================================

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("Error: GEMINI_API_KEY no encontrada.")
    exit(1)

genai.configure(api_key=api_key)

# Usamos el modelo solicitado: gemini-3-pro-preview
# Si este modelo específico no está disponible, se puede hacer fallback a gemini-1.5-pro
try:
    model = genai.GenerativeModel('gemini-3-pro-preview') # Usamos 1.5 Pro como base sólida, cambiar a gemini-3-pro-preview si se confirma acceso
except:
    model = genai.GenerativeModel('gemini-1.5-pro-latest')

# ==========================================
# FUNCIONES GIT
# ==========================================

def get_changed_ts_files():
    """
    Obtiene la lista de archivos TypeScript (.ts, .tsx) modificados en el último commit.
    Usa 'git diff' para comparar HEAD con su ancestro inmediato.
    """
    try:
        # git diff --name-only HEAD~1 HEAD
        # Nota: En GitHub Actions actions/checkout, a veces se necesita fetch-depth: 0 o 2 
        # para tener historia suficiente.
        result = subprocess.run(
            ['git', 'diff', '--name-only', 'HEAD~1', 'HEAD'],
            capture_output=True,
            text=True,
            check=True
        )
        files = result.stdout.splitlines()
        
        # Filtrar solo archivos .ts y .tsx
        ts_files = [f for f in files if f.endswith(('.ts', '.tsx')) and os.path.exists(f)]
        return ts_files
    except subprocess.CalledProcessError as e:
        print(f"Error ejecutando git diff: {e}")
        return []

# ==========================================
# INTERACCIÓN CON GEMINI
# ==========================================

def optimize_file(file_path):
    print(f"Optimizando: {file_path}")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"No se pudo leer {file_path}: {e}")
        return False

    prompt = f"""
    Actúa como un experto en TypeScript y rendimiento web.
    Tu tarea es OPTIMIZAR el siguiente código TypeScript.
    
    OBJETIVOS DE OPTIMIZACIÓN:
    1. Tipado Fuerte: Asegúrate de que no haya 'any' implícitos y usa tipos/interfaces claros.
    2. Rendimiento: Mejora bucles, evita re-renderizados innecesarios (si es React), usa algoritmos eficientes.
    3. Limpieza: Código DRY (Don't Repeat Yourself), nombres de variables descriptivos.
    4. Modernización: Usa las últimas características estables de ES6+ y TypeScript.
    
    INSTRUCCIONES DE SALIDA:
    - Devuelve el código completo optimizado.
    - AÑADE COMENTARIOS EXPLICATIVOS breves en el código (usando // o /** */) donde hayas realizado mejoras significativas, explicando POR QUÉ es mejor.
    - NO añadas explicaciones previas ni posteriores fuera del bloque de código.
    - NO uses bloques de markdown (```typescript ... ```). Si los usas, asegúrate de que sea fácil de limpiar.
    
    CÓDIGO A OPTIMIZAR ({file_path}):
    
    {content}
    """
    
    try:
        response = model.generate_content(prompt)
        optimized_code = response.text
        
        # Limpieza básica de markdown
        lines = optimized_code.split('\n')
        if lines and lines[0].strip().startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
            
        clean_code = "\n".join(lines)
        
        # Escribir de vuelta al archivo
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(clean_code)
            
        print(f"Optimización completada para {file_path}")
        return True
        
    except Exception as e:
        print(f"Error al optimizar con Gemini: {e}")
        return False

# ==========================================
# MAIN
# ==========================================

def main():
    print("Iniciando escáner de optimización TypeScript...")
    
    changed_files = get_changed_ts_files()
    
    if not changed_files:
        print("No se detectaron archivos TypeScript modificados en el último commit.")
        return

    print(f"Archivos encontrados: {len(changed_files)}")
    
    files_processed = 0
    for file in changed_files:
        if optimize_file(file):
            files_processed += 1
            
    if files_processed > 0:
        print(f"Se optimizaron {files_processed} archivos.")
    else:
        print("No se realizaron cambios.")

if __name__ == "__main__":
    main()
