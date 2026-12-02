import os
import subprocess
import sys
import requests
from openai import OpenAI

def main():
    base_ref = os.environ["BASE_REF"]
    
    # 1. Obtener solo los cambios del PR
    diff = subprocess.check_output(
        ["git", "diff", f"origin/{base_ref}...HEAD"], text=True
    )

    if not diff.strip():
        print("No hay cambios para revisar.")
        sys.exit(0)

    # 2. Llamar a GitHub Models (Gratis con GITHUB_TOKEN)
     client = OpenAI(
        base_url="https://github.ai",
        api_key=os.environ["GITHUB_TOKEN"],
    )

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

    response = client.chat.completions.create(
        model="openai/gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
    )

    review = response.choices[0].message.content
    print(review)

    # 3. Publicar el comentario en el PR
    url = f"https://github.com{os.environ['REPO']}/issues/{os.environ['PR_NUMBER']}/comments"
    headers = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}
    requests.post(url, json={"body": f"### 🤖 AI Code Review\n\n{review}"}, headers=headers)

    # 4. Poner el check en rojo si el agente rechazó el código
    if "RECHAZADO" in review:
        sys.exit(1)

if __name__ == "__main__":
    main()
