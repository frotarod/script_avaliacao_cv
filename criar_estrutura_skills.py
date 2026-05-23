import argparse
import os

import pandas as pd


DESKTOP_PATH = os.path.join(os.path.expanduser("~"), "Desktop", "scripts_rh")
CV_DIR = os.path.join(DESKTOP_PATH, "cv_candidato")
PERFIL_DIR = os.path.join(DESKTOP_PATH, "perfil_candidato")
OUTPUT_DIR = os.path.join(DESKTOP_PATH, "resultado")
SKILL_FILE = os.path.join(PERFIL_DIR, "skills.xlsx")

COLUNAS_SKILLS = [
    "Habilidade principal",
    "Habilidade secundaria",
    "Tempo",
]


def criar_pastas():
    pastas = [DESKTOP_PATH, CV_DIR, PERFIL_DIR, OUTPUT_DIR]
    for pasta in pastas:
        os.makedirs(pasta, exist_ok=True)
    return pastas


def criar_arquivo_skills(sobrescrever=False):
    if os.path.exists(SKILL_FILE) and not sobrescrever:
        print(f"Arquivo de skills ja existe: {SKILL_FILE}")
        print("Use --sobrescrever para recriar o arquivo vazio.")
        return False

    df = pd.DataFrame(columns=COLUNAS_SKILLS)
    df.to_excel(SKILL_FILE, index=False)
    print(f"Arquivo de skills criado: {SKILL_FILE}")
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Cria as pastas do robo de CVs e o arquivo skills.xlsx."
    )
    parser.add_argument(
        "--sobrescrever",
        action="store_true",
        help="Recria o arquivo skills.xlsx mesmo que ele ja exista.",
    )
    args = parser.parse_args()

    print("--- Criando estrutura do robo de CVs ---")

    for pasta in criar_pastas():
        print(f"Pasta pronta: {pasta}")

    criar_arquivo_skills(sobrescrever=args.sobrescrever)

    print("\nEstrutura finalizada.")
    print(f"Coloque os curriculos em PDF em: {CV_DIR}")
    print(f"Preencha as skills em: {SKILL_FILE}")
    print(f"O ranking sera salvo em: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
