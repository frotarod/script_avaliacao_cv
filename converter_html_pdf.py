import os
from playwright.sync_api import sync_playwright

# Configuração do caminho relativo ao Desktop
DESKTOP_PATH = os.path.join(os.path.expanduser("~"), "Desktop")
CV_HTML_DIR = os.path.join(DESKTOP_PATH, "cv_em_html")

def converter_html_para_pdf():
    print(f"--- Iniciando Conversão com Alta Fidelidade (Playwright) ---")
    
    if not os.path.exists(CV_HTML_DIR):
        print(f"ERRO: Pasta não encontrada: {CV_HTML_DIR}")
        return

    arquivos_html = [f for f in os.listdir(CV_HTML_DIR) if f.lower().endswith(".html")]
    
    if not arquivos_html:
        print("Nenhum arquivo .html encontrado.")
        return

    with sync_playwright() as p:
        # Inicia o navegador (headless)
        browser = p.chromium.launch()
        
        for file in arquivos_html:
            html_path = os.path.join(CV_HTML_DIR, file)
            pdf_name = file.rsplit('.', 1)[0] + ".pdf"
            pdf_path = os.path.join(CV_HTML_DIR, pdf_name)
            
            try:
                page = browser.new_page()
                
                # O caminho do arquivo precisa do prefixo 'file://' para carregar estilos locais
                absolute_html_path = f"file:///{os.path.abspath(html_path).replace('\\', '/')}"
                
                # Abre o HTML no navegador
                page.goto(absolute_html_path, wait_until="networkidle")
                
                # Gera o PDF preservando o estilo (print background)
                page.pdf(
                    path=pdf_path, 
                    format="A4",
                    print_background=True,
                    margin={"top": "1cm", "right": "1cm", "bottom": "1cm", "left": "1cm"}
                )
                
                print(f"Sucesso (Estilo Preservado): {file} -> {pdf_name}")
                page.close()
                
            except Exception as e:
                print(f"Erro ao converter {file}: {e}")

        browser.close()

if __name__ == "__main__":
    converter_html_para_pdf()
