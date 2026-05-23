# 🤖 Robô de Triagem de Currículos (Analisador de CVs)

Este projeto automatiza a triagem de currículos em PDF, comparando as habilidades dos candidatos com os requisitos de uma vaga definidos em uma planilha Excel. Ele gera um ranking colorido baseado na aderência (score) e tempo de experiência.

---

## 🛠️ Funcionalidades Principais

*   **Extração de Texto de PDF:** Lê currículos digitais e extrai o conteúdo para análise.
*   **Busca Inteligente:** Localiza habilidades principais e secundárias (Ignore Case & Contains).
*   **Detector de Experiência:** Identifica automaticamente o maior tempo de experiência (em anos) citado no currículo.
*   **Conversão HTML para PDF:** Inclui um script de alta fidelidade para converter currículos em HTML para PDF preservando o estilo visual.
*   **Criação da Estrutura:** Cria automaticamente as pastas do projeto e o arquivo `skills.xlsx`.
*   **Ranking Colorido:** Gera um arquivo Excel (`ranking_colorido.xlsx`) com sinalização visual (Verde, Amarelo, Vermelho).

---

## 👣 Passo 1: Instalação das Dependências

Para o robô funcionar, você precisa do Python instalado e das seguintes bibliotecas:

```bash
pip install pandas pdfplumber openpyxl playwright xhtml2pdf
python -m playwright install chromium
```

> **Nota:** O `playwright` é necessário apenas se você for usar o conversor de HTML para PDF.

---

## 📂 Passo 2: Organização das Pastas

O robô busca os arquivos no seu **Desktop** (Área de Trabalho), na pasta `scripts_rh`:

1.  `Desktop/scripts_rh/cv_candidato/`: Coloque aqui os currículos em **PDF**.
2.  `Desktop/scripts_rh/perfil_candidato/`: Coloque o arquivo `skills.xlsx`.
3.  `Desktop/scripts_rh/resultado/`: Onde o ranking final será salvo.
4.  `Desktop/cv_em_html/`: (Opcional) Coloque aqui arquivos HTML que deseja converter para PDF.

Para criar automaticamente as pastas e o arquivo `skills.xlsx`, execute:

```bash
python criar_estrutura_skills.py
```

Se quiser recriar o arquivo `skills.xlsx` mesmo que ele já exista, execute:

```bash
python criar_estrutura_skills.py --sobrescrever
```

---

## 📊 Passo 3: Configurando o Excel de Skills

O arquivo `skills.xlsx` deve conter as seguintes colunas:
*   **habilidade principal**: Competências obrigatórias (Peso maior).
*   **habilidade secundaria**: Competências desejáveis (Peso menor).
*   **tempo**: Mínimo de anos de experiência exigidos para a vaga.

---

## 🚀 Passo 4: Execução

### Para analisar os currículos:
```bash
python robo_analisador_cv.py
```

### Para criar as pastas e o arquivo de skills:
```bash
python criar_estrutura_skills.py
```

### Para converter currículos HTML para PDF (com estilo):
```bash
python converter_html_pdf.py
```

---

## 🎨 Entendendo o Ranking (Cores)

No arquivo `ranking_colorido.xlsx`, a coluna **Aderência (%)** será colorida automaticamente:
*   🔴 **Vermelho (0% a 30%)**: Baixa aderência ou reprovado por tempo de experiência insuficiente.
*   🟡 **Amarelo (31% a 60%)**: Aderência média.
*   🟢 **Verde (70% a 100%)**: Alta aderência - Candidato ideal!

---
*Desenvolvido para otimizar processos de Recrutamento e Seleção.*
