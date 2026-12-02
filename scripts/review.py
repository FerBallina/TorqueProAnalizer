import os
import subprocess
import sys
import requests

def main():
    base_ref = os.environ["BASE_REF"]
    token = os.environ["GITHUB_TOKEN"]
    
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
{diff[:15000]}
"""

    # 2. Llamar a GitHub Models directamente por HTTP
    endpoint = "https://azure.com"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1,
    }

    res = requests.post(endpoint, headers=headers, json=payload)
    
    if res.status_code != 200:
        print(f"Error de API ({res.status_code}): {res.text}")
        sys.exit(1)

    review = res.json()["choices"][0]["message"]["content"]
    print(review)

    # 3. Publicar el comentario en el PR
    pr_url = f"https://github.com{os.environ['REPO']}/issues/{os.environ['PR_NUMBER']}/comments"
    requests.post(
        pr_url,
        json={"body": f"### 🤖 AI Code Review\n\n{review}"},
        headers={"Authorization": f"Bearer {token}"},
    )

    # 4. Poner el check en rojo si el agente rechazó el código
    if "RECHAZADO" in review:
        sys.exit(1)

if __name__ == "__main__":
    main()
