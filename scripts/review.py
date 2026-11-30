import os
import subprocess
import google.generativeai as genai

# 1. Configurar el modelo con tu API Key
genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel("gemini-2.5-flash")

# 2. Obtener los cambios (diff) del Pull Request
diff = subprocess.check_output(["git", "diff", "origin/main...HEAD"]).decode("utf-8")

if not diff.strip():
    print("No hay cambios para revisar.")
    exit(0)

# 3. Prompt del agente especializado
prompt = f"""
Actúa como un Senior Software Engineer haciendo Code Review.
Revisa el siguiente 'git diff' buscando bugs críticos, problemas de seguridad o malas prácticas graves.
Sé breve y directo.
Si encuentras un error crítico que rompa producción o sea inseguro, empieza tu respuesta exactamente con la palabra: BLOQUEAR.
De lo contrario, empieza con: APROBADO.

Cambios:
{diff}
"""

response = model.generate_content(prompt)
review_text = response.text

print("=== RESULTADO DEL AGENTE DE REVIEW ===")
print(review_text)

# 4. Si el agente dice BLOQUEAR, fallamos el pipeline (exit 1)
if review_text.strip().startswith("BLOQUEAR"):
    print("❌ El agente bloqueó el PR por errores críticos.")
    exit(1)

print("✅ Code review aprobado.")
