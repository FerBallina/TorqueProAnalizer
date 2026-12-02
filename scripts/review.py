"""
    Modelos disponibles en tu cuenta: ['models/gemini-2.5-flash-preview-tts', 'models/gemini-2.5-pro-preview-tts', 
    'models/gemma-4-26b-a4b-it', 'models/gemma-4-31b-it', 'models/gemini-flash-latest', 'models/gemini-flash-lite-latest', 
    'models/gemini-pro-latest', 'models/gemini-2.5-pro', 'models/gemini-2.5-flash', 'models/gemini-2.5-flash-lite', 
    'models/gemini-2.5-flash-image', 'models/gemini-3-flash-preview', 'models/gemini-3.1-pro-preview', 
    'models/gemini-3.1-pro-preview-customtools', 'models/gemini-3.1-flash-lite-preview', 'models/gemini-3.1-flash-lite', 
    'models/gemini-3-pro-image-preview', 'models/gemini-3-pro-image', 'models/nano-banana-pro-preview', 'models/gemini-3.1-flash-image-preview',
    'models/gemini-3.1-flash-image', 'models/gemini-3.1-flash-lite-image', 'models/gemini-nano-banana-2.1', 'models/gemini-3.5-flash', 
    'models/gemini-3.5-flash-lite', 'models/gemini-omni-flash-preview', 'models/gemini-omni-1.1-flash', 'models/gemini-omni-1.2-flash', 
    'models/gemini-3.5-transcribe', 'models/gemini-3.6-flash', 'models/gemini-3.7-flash', 'models/gemini-3.8-flash', 'models/gemini-4-argon',
    'models/gemini-4-carbon', 'models/gemini-4-hydrogen', 'models/gemini-4-neon', 'models/lyria-3-clip-preview', 'models/lyria-3-pro-preview', 
    'models/lyria-3.5', 'models/gemini-3.1-flash-tts-preview', 'models/gemini-3.8-flash-tts', 'models/gemini-3.8-flash-lite-tts', 'models/gemini-robotics-er-2-preview', 
    'models/gemini-2.5-computer-use-preview-10-2025', 'models/antigravity-preview-05-2026', 'models/antigravity-preview-09-2026', 'models/antigravity-preview-latest', 
    'models/deep-research-max-preview-04-2026', 'models/deep-research-preview-04-2026']
    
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
"""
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

    # 2. Llamar a Gemini API con fallback automático ante saturación (503)
    sub = "generativelanguage"
    domain = "googleapis.com"
    models = [
        "models/gemini-flash-latest",
        "models/gemini-flash-lite-latest",
        "models/gemini-3.5-flash-lite",
        "models/gemini-3.8-flash",
    ]

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": gemini_key.strip(),
    }
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.1},
    }

    res = None
    for model in models:
        url = f"https://{sub}.{domain}/v1beta/{model}:generateContent"
        print(f"Intentando revisión con {model}...")
        res = requests.post(url, headers=headers, json=payload)
        if res.status_code == 200:
            break
        if res.status_code in (429, 503):
            print(f"{model} saturado ({res.status_code}), probando el siguiente...")
            continue
        break

    if res is None or res.status_code != 200:
        print(f"Error de API ({res.status_code}): {res.text}")
        sys.exit(1)


    review = res.json()["candidates"][0]["content"]["parts"][0]["text"]
    print(review)

    # 3. Publicar el comentario en el PR
    gh_host = "github.com"
    repo = os.environ["REPO"]
    pr_num = os.environ["PR_NUMBER"]
    pr_url = f"https://{gh_host}/repos/{repo}/issues/{pr_num}/comments"

    gh_headers = {
        "Authorization": f"Bearer {gh_token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    comment_res = requests.post(
        pr_url,
        json={"body": f"### 🤖 AI Code Review\n\n{review}"},
        headers=gh_headers,
    )
    print(f"Comentario en PR (status {comment_res.status_code}): {comment_res.text}")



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
