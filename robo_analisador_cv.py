import os
import pdfplumber
import pandas as pd
import re
from openpyxl import load_workbook
from openpyxl.styles import PatternFill

# Definição dos caminhos
DESKTOP_PATH = os.path.join(os.path.expanduser("~"), "Desktop", "scripts_rh")
CV_DIR = os.path.join(DESKTOP_PATH, "cv_candidato")
SKILL_FILE = os.path.join(DESKTOP_PATH, "perfil_candidato", "skills.xlsx")
OUTPUT_DIR = os.path.join(DESKTOP_PATH, "resultado")

os.makedirs(CV_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


def carregar_skills():
    if not os.path.exists(SKILL_FILE):
        print(f"ERRO: Arquivo não encontrado: {SKILL_FILE}")
        return None
    try:
        df = pd.read_excel(SKILL_FILE)
        df.columns = [str(c).strip().lower() for c in df.columns]
        return df
    except Exception as e:
        print(f"Erro ao carregar Excel: {e}")
        return None


def extrair_texto_pdf(path):
    texto = ""
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    texto += page_text + " "
    except Exception as e:
        print(f"Erro ao ler {os.path.basename(path)}: {e}")
    
    # Limpeza básica: remove quebras de linha com hífens e normaliza espaços
    texto = texto.replace("-\n", "").replace("- ", "")
    return re.sub(r'\s+', ' ', texto).lower().strip()


def extrair_maior_tempo_experiencia(texto):
    padrao = r"(\d+)\s*(?:anos?|yrs?|years?|annee?s?)"
    matches = re.findall(padrao, texto)
    if matches:
        return max(int(m) for m in matches)
    return 0


def avaliar_cv(texto, df_skills):
    score = 0
    total_peso = 0
    reprovado = False
    encontradas = []
    faltantes = []

    tempo_candidato = extrair_maior_tempo_experiencia(texto)

    for _, row in df_skills.iterrows():
        # Habilidade Principal
        if 'habilidade principal' in row and pd.notna(row['habilidade principal']):
            hab_p = str(row['habilidade principal']).lower().strip()
            tempo_req = row.get('tempo', 0)
            if pd.isna(tempo_req): tempo_req = 0

            peso = 1.5
            total_peso += peso

            if hab_p in texto:
                if tempo_candidato < tempo_req:
                    reprovado = True
                    faltantes.append(f"{hab_p} (Tempo insuficiente)")
                else:
                    score += peso
                    encontradas.append(hab_p)
            else:
                faltantes.append(hab_p)

        # Habilidade Secundária
        if 'habilidade secundaria' in row and pd.notna(row['habilidade secundaria']):
            hab_s = str(row['habilidade secundaria']).lower().strip()
            peso = 0.5
            total_peso += peso
            
            if hab_s in texto:
                score += peso
                encontradas.append(hab_s)
            else:
                faltantes.append(hab_s)

    nota = 0.0 if reprovado else (score / total_peso * 100 if total_peso > 0 else 0)

    return {
        "nota": round(float(nota), 2),
        "encontradas": encontradas,
        "faltantes": faltantes,
        "tempo": tempo_candidato
    }


def aplicar_cores_excel(caminho_arquivo):
    if not os.path.exists(caminho_arquivo): return
    
    wb = load_workbook(caminho_arquivo)
    ws = wb.active

    # Cores de fundo
    red_fill = PatternFill(start_color="FF9999", end_color="FF9999", fill_type="solid")
    yellow_fill = PatternFill(start_color="FFFF99", end_color="FFFF99", fill_type="solid")
    green_fill = PatternFill(start_color="99FF99", end_color="99FF99", fill_type="solid")

    col_aderencia = None
    for cell in ws[1]:
        if cell.value == "Aderência (%)":
            col_aderencia = cell.column
            break

    if col_aderencia:
        for row in range(2, ws.max_row + 1):
            cell = ws.cell(row=row, column=col_aderencia)
            valor = cell.value
            if isinstance(valor, (int, float)):
                if valor <= 30:
                    cell.fill = red_fill
                elif valor <= 60:
                    cell.fill = yellow_fill
                elif valor >= 70:
                    cell.fill = green_fill

    wb.save(caminho_arquivo)


def main():
    print("--- Processando Currículos ---")
    df_skills = carregar_skills()
    if df_skills is None: return

    arquivos_pdf = [f for f in os.listdir(CV_DIR) if f.lower().endswith(".pdf")]
    if not arquivos_pdf:
        print(f"Nenhum PDF encontrado em: {CV_DIR}")
        return

    resultados = []
    for file in arquivos_pdf:
        path = os.path.join(CV_DIR, file)
        texto = extrair_texto_pdf(path)
        analise = avaliar_cv(texto, df_skills)
        
        competencias_achadas = ", ".join(analise["encontradas"]) if analise["encontradas"] else "Nenhuma"
        print(f"Arquivo: {file} | Aderência: {analise['nota']}% | Encontradas: {competencias_achadas}")

        resultados.append({
            "Candidato": file,
            "Aderência (%)": analise["nota"],
            "Encontradas": ", ".join(analise["encontradas"]),
            "Faltantes": ", ".join(analise["faltantes"]),
            "Exp. Detectada": analise["tempo"]
        })

    output_path = os.path.join(OUTPUT_DIR, "ranking_colorido.xlsx")
    df_result = pd.DataFrame(resultados).sort_values(by="Aderência (%)", ascending=False)
    df_result.to_excel(output_path, index=False)

    aplicar_cores_excel(output_path)
    print(f"\nProcessamento finalizado! Ranking salvo em: {output_path}")


if __name__ == "__main__":
    main()
