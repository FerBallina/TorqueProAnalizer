import os
import subprocess
from openai import OpenAI

# 1. Conectar con el endpoint actual de GitHub Models
client = OpenAI(
    base_url="https://models.github.ai/inference",
    api_key=os.environ["GITHUB_TOKEN"],
)

# 2. Obtener los cambios del Pull Request
diff = subprocess.check_output(["git", "diff", "origin/main...HEAD"]).decode("utf-8")

if not diff.strip():
    print("No hay cambios para revisar.")
    exit(0)

# 3. Pedirle el review al modelo (con prefijo openai/)
response = client.chat.completions.create(
    model="openai/gpt-4o-mini",
    messages=[
        {
            "role": "system",
            "content": (
                "Actúa como un Senior Java Software Engineer haciendo Code Review. "
                "Revisa el 'git diff' buscando bugs críticos, errores de sintaxis, "
                "problemas de seguridad o malas prácticas graves. Sé breve y directo. "
                "Si encuentras un error crítico que rompa producción o sea inseguro, "
                "empieza tu respuesta exactamente con la palabra: BLOQUEAR. "
                "De lo contrario, empieza con: APROBADO."
            ),
        },
        {"role": "user", "content": f"Revisa estos cambios:\n\n{diff}"},
    ],
)

review_text = response.choices[0].message.content

print("=== RESULTADO DEL AGENTE DE REVIEW ===")
print(review_text)

# 4. Bloquear el pipeline si empieza con BLOQUEAR
if review_text.strip().startswith("BLOQUEAR"):
    print("❌ El agente bloqueó el PR por errores críticos.")
    exit(1)

print("✅ Code review aprobado.")
