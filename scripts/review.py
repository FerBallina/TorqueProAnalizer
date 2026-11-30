import json
import os
import subprocess
import urllib.error
import urllib.request

# 1. Obtener los cambios del Pull Request
diff = subprocess.check_output(["git", "diff", "origin/main...HEAD"]).decode("utf-8")

if not diff.strip():
    print("No hay cambios para revisar.")
    exit(0)

# 2. Preparar la petición directa a GitHub Models
url = "https://models.github.ai/inference/chat/completions"
headers = {
    "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
    "Content-Type": "application/json",
}

payload = {
    "model": "openai/gpt-4o-mini",
    "messages": [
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
}

req = urllib.request.Request(
    url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
)

# 3. Ejecutar y manejar cualquier respuesta del servidor
try:
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        review_text = data["choices"][0]["message"]["content"]
except urllib.error.HTTPError as e:
    error_body = e.read().decode("utf-8")
    print(f"❌ Error HTTP {e.code} de GitHub Models: {error_body}")
    exit(1)

print("=== RESULTADO DEL AGENTE DE REVIEW ===")
print(review_text)

# 4. Bloquear el pipeline si empieza con BLOQUEAR
if review_text.strip().startswith("BLOQUEAR"):
    print("❌ El agente bloqueó el PR por errores críticos.")
    exit(1)

print("✅ Code review aprobado.")
