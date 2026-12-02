import os
import subprocess
import sys
import requests

def main():
    base_ref = os.environ["BASE_REF"]
    gh_token = os.environ["GITHUB_TOKEN"]
    gemini_key = os.environ["GEMINI_API_KEY"]

    # 1. Obtener solo los cambios del PR
    diff = subprocess.check_output(
        ["git", "diff", f"origin/{base_ref}...HEAD"], text=True
    )

    if not diff.strip():
        print("No hay cambios para revisar.")
        sys.exit(0)

    prompt = f"""Eres un revisor de código Java senior. Revisa el siguiente git diff y busca:
1. Contraseñas, tokens o secretos hardcodeados.
2. Errores de sintaxis o tipos mal escritos (ej: .classs en lugar de .class).
3. Malas prácticas o bugs evidentes.

Responde en español de forma breve y directa.
Si encuentras al menos un problema crítico o error de compilación/seguridad, termina tu respuesta exactamente con la palabra: RECHAZADO
Si todo está bien, termina con: APROBADO

Diff:
{diff[:25000]}
"""

    # 2. Consultar qué modelos tiene activos tu API Key hoy
    api_host = "https://generativelanguage.googleapis.com"
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": gemini_key.strip(),
    }

    models_res = requests.get(f"{api_host}/v1beta/models", headers=headers)
    if models_res.status_code != 200:
        print(f"Error listando modelos ({models_res.status_code}): {models_res.text[:500]}")
        sys.exit(1)

    available = [
        m["name"] for m in models_res.json().get("models", [])
        if "generateContent" in m.get("supportedGenerationMethods", [])
    ]
    print("Modelos disponibles en tu cuenta:", available)

    # Elegir el primer modelo Flash o Hydrogen disponible
    chosen = next(
        (m for m in available if "flash" in m or "hydrogen" in m),
        available[0] if available else None
    )
    if not chosen:
        print("No se encontraron modelos compatibles con generateContent.")
        sys.exit(1)

    print(f"Usando modelo: {chosen}")

    # 3. Ejecutar el Code Review con el modelo detectado
    url = f"{api_host}/v1beta/{chosen}:generateContent"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.1},
    }

    res = requests.post(url, headers=headers, json=payload)



    if res.status_code != 200:
        print(f"Error de API ({res.status_code}): {res.text}")
        sys.exit(1)

    review = res.json()["candidates"][0]["content"]["parts"][0]["text"]
    print(review)

    # 3. Publicar el comentario en el PR
    pr_url = f"https://github.com{os.environ['REPO']}/issues/{os.environ['PR_NUMBER']}/comments"
    requests.post(
        pr_url,
        json={"body": f"### 🤖 AI Code Review\n\n{review}"},
        headers={"Authorization": f"Bearer {gh_token}"},
    )

    # 4. Poner el check en rojo si el agente rechazó el código
    if "RECHAZADO" in review:
        sys.exit(1)

if __name__ == "__main__":
    main()
