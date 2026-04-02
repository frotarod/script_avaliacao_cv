# leitor de Markdown
https://markdownlivepreview.com/

copie o conteudo abaixo no link acima 

# 🤖 Robô de Triagem de Currículos (Analysis)

Este robô foi criado para ajudar o RH a ler centenas de currículos em PDF automaticamente e dizer quais candidatos têm as habilidades e o tempo de experiência que a vaga exige.

---

## 👣 Passo 1: Instalando o "Motor" (Python)

Para o robô funcionar, seu computador precisa do **Python** (que é a linguagem que ele entende).

### No Windows:
1.  Acesse o site: [python.org/downloads](https://www.python.org/downloads/)
2.  Clique no botão amarelo **"Download Python 3.xx.x"**.
3.  **MUITO IMPORTANTE:** Ao abrir o instalador, marque a caixinha **"Add Python to PATH"** antes de clicar em "Install Now".
4.  Após terminar, abra o seu terminal (digite `cmd` na busca do Windows) e digite:
    `python --version` (Deve aparecer algo como Python 3.12.x).

### No Linux (Ubuntu/Debian):
1.  Abra o terminal (Ctrl+Alt+T) e digite:
    `sudo apt update && sudo apt install python3 python3-pip`
2.  Verifique a instalação com:
    `python3 --version`

---

## 👣 Passo 2: Preparando as Ferramentas do Robô

Agora que você tem o Python, precisamos instalar os "acessórios" que permitem ao robô ler PDFs e criar planilhas coloridas.

No seu terminal (CMD ou Terminal do Linux), copie e cole este comando único:

```bash
pip install pandas pdfplumber openpyxl
```

---

## 📂 Passo 3: Organizando as Pastas

O robô é organizado. Ele vai procurar tudo em uma pasta chamada `scripts_rh` na sua **Área de Trabalho (Desktop)**. Crie essa estrutura:

1.  Crie uma pasta chamada `scripts_rh` no seu Desktop.
2.  Dentro dela, crie estas subpastas:
    *   `cv_candidato`: Cole aqui todos os currículos em **PDF** que você recebeu.
    *   `perfil_candidato`: Coloque aqui o arquivo **skills.xlsx** (com as exigências da vaga).
    *   `resultado`: Deixe vazia, o robô vai criar o ranking aqui.

---

## 📊 Passo 4: Como configurar o arquivo de Skills

Abra o arquivo `skills.xlsx` e preencha assim:
*   **habilidade principal**: O que é obrigatório (Ex: Java, Python, SQL).
*   **habilidade secundaria**: O que é desejável (Ex: Docker, Inglês).
*   **tempo**: Quantos anos de experiência total o candidato deve ter no currículo.

---

## 🚀 Passo 5: Colocando o Robô para Trabalhar

1.  Com tudo organizado, abra o terminal na pasta do projeto.
2.  Digite o comando:
    ```bash
    python robo_analisador_cv.py
    ```
3.  O robô vai avisar no terminal cada currículo que ele ler.
4.  Ao final, vá na pasta `resultado` e abra o arquivo **ranking_colorido.xlsx**.

### 🎨 O que significam as cores no resultado?
*   🔴 **Vermelho (0% a 30%)**: Candidato com pouca aderência ou tempo de experiência abaixo do exigido.
*   🟡 **Amarelo (31% a 60%)**: Candidato médio, possui algumas habilidades mas faltam outras.
*   🟢 **Verde (70% a 100%)**: Candidato ideal! Possui as habilidades e o tempo de casa exigido.

---
*Dúvidas técnicas? Entre em contato com o desenvolvedor responsável.*
