import argparse
import html
import json
import os
from datetime import datetime
from urllib.parse import urlparse, urlunparse

import pandas as pd
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright


ENV_FILE = ".env-script"


def carregar_env(caminho_env):
    config = {}
    if not os.path.exists(caminho_env):
        raise FileNotFoundError(f"Arquivo de configuracao nao encontrado: {caminho_env}")

    with open(caminho_env, "r", encoding="utf-8") as arquivo:
        for linha in arquivo:
            linha = linha.strip()
            if not linha or linha.startswith("#") or "=" not in linha:
                continue
            chave, valor = linha.split("=", 1)
            config[chave.strip()] = valor.strip().strip('"').strip("'")

    return config


def expandir_caminho(caminho):
    return os.path.abspath(os.path.expandvars(os.path.expanduser(caminho)))


def config_bool(config, chave, padrao=False):
    valor = config.get(chave, str(padrao)).strip().lower()
    return valor in {"1", "true", "sim", "yes", "y"}


def config_int(config, chave, padrao):
    try:
        return int(config.get(chave, padrao))
    except (TypeError, ValueError):
        return padrao


def validar_url_linkedin(url):
    url = url.strip()
    parsed = urlparse(url)

    if not parsed.scheme:
        url = "https://" + url
        parsed = urlparse(url)

    host = parsed.netloc.lower()
    if "linkedin.com" not in host or not parsed.path.startswith("/in/"):
        raise ValueError("Informe uma URL de perfil do LinkedIn no formato https://www.linkedin.com/in/perfil/")

    return urlunparse((parsed.scheme, parsed.netloc, parsed.path.rstrip("/") + "/", "", "", ""))


def montar_url_detalhes(url_perfil, secao):
    parsed = urlparse(url_perfil)
    partes = [parte for parte in parsed.path.split("/") if parte]
    if len(partes) < 2:
        raise ValueError("URL do perfil LinkedIn invalida.")

    path = f"/{partes[0]}/{partes[1]}/details/{secao}/"
    return urlunparse((parsed.scheme, parsed.netloc, path, "", "", ""))


def aguardar_login_se_necessario(page, segundos, headless=False):
    url_atual = page.url.lower()
    if "login" not in url_atual and "checkpoint" not in url_atual:
        return

    print("Login do LinkedIn necessario.")
    if headless:
        print(f"Aguardando {segundos} segundos para a sessao ser validada.")
        page.wait_for_timeout(segundos * 1000)
        return

    print("Use a janela do navegador para entrar na sua conta autorizada.")
    input("Depois que o perfil carregar, pressione ENTER para continuar...")


def rolar_pagina(page, max_scrolls):
    altura_anterior = 0
    for _ in range(max_scrolls):
        page.mouse.wheel(0, 2500)
        page.wait_for_timeout(1000)
        altura_atual = page.evaluate("document.body.scrollHeight")
        if altura_atual == altura_anterior:
            break
        altura_anterior = altura_atual


def limpar_linhas(texto):
    ignorar = {
        "",
        "show more",
        "show less",
        "exibir mais",
        "exibir menos",
        "see more",
        "see less",
    }
    linhas = []
    for linha in texto.splitlines():
        linha = " ".join(linha.strip().split())
        if linha.lower() not in ignorar:
            linhas.append(linha)
    return linhas


def limpar_texto(texto):
    return " ".join(str(texto or "").split()).strip()


def texto_item_limpo(texto):
    linhas = limpar_linhas(texto)
    resultado = []
    vistos = set()
    for linha in linhas:
        chave = linha.lower()
        if chave not in vistos:
            vistos.add(chave)
            resultado.append(linha)
    return "\n".join(resultado).strip()


def extrair_itens_da_pagina(page):
    seletores = [
        "main li.pvs-list__paged-list-item",
        "main li.artdeco-list__item",
        "main div.pvs-entity",
    ]

    textos = []
    for seletor in seletores:
        elementos = page.locator(seletor)
        total = elementos.count()
        if total == 0:
            continue

        for indice in range(total):
            texto = texto_item_limpo(elementos.nth(indice).inner_text(timeout=5000))
            if texto:
                textos.append(texto)

        if textos:
            break

    if not textos:
        texto_main = page.locator("main").inner_text(timeout=5000)
        textos = [texto_item_limpo(texto_main)]

    return remover_duplicados(textos)


def primeiro_texto(page, seletores):
    for seletor in seletores:
        try:
            locator = page.locator(seletor).first
            if locator.count() > 0:
                texto = limpar_texto(locator.inner_text(timeout=3000))
                if texto:
                    return texto
        except Exception:
            continue
    return ""


def extrair_resumo_perfil(page):
    nome = primeiro_texto(page, ["main h1", "h1"])
    headline = primeiro_texto(
        page,
        [
            "main div.text-body-medium",
            "main .pv-text-details__left-panel .text-body-medium",
        ],
    )
    localizacao = primeiro_texto(
        page,
        [
            "main span.text-body-small.inline.t-black--light.break-words",
            "main .pv-text-details__left-panel span.text-body-small",
        ],
    )
    return {
        "nome": nome or "Perfil LinkedIn",
        "headline": headline,
        "localizacao": localizacao,
    }


def compactar_item_para_pdf(item):
    linhas = limpar_linhas(item)
    if not linhas:
        return {"titulo": "", "subtitulo": "", "descricao": ""}

    titulo = linhas[0]
    subtitulo = linhas[1] if len(linhas) > 1 else ""
    descricao = " ".join(linhas[2:]) if len(linhas) > 2 else ""
    return {
        "titulo": titulo,
        "subtitulo": subtitulo,
        "descricao": descricao,
    }


def renderizar_lista_experiencias(experiencias):
    if not experiencias:
        return '<p class="muted">Nenhuma experiencia encontrada.</p>'

    blocos = []
    for item in experiencias:
        exp = compactar_item_para_pdf(item)
        descricao = (
            f'<p class="description">{html.escape(exp["descricao"])}</p>'
            if exp["descricao"]
            else ""
        )
        blocos.append(
            f"""
            <article class="experience">
                <h3>{html.escape(exp["titulo"])}</h3>
                <p class="subtitle">{html.escape(exp["subtitulo"])}</p>
                {descricao}
            </article>
            """
        )
    return "\n".join(blocos)


def renderizar_skills(skills):
    skills_limpas = []
    for item in skills:
        linhas = limpar_linhas(item)
        if linhas:
            skills_limpas.append(linhas[0])

    skills_limpas = remover_duplicados(skills_limpas)
    if not skills_limpas:
        return '<p class="muted dark">Nenhuma skill encontrada.</p>'

    return "\n".join(
        f'<span class="skill">{html.escape(skill)}</span>' for skill in skills_limpas
    )


def montar_html_pdf(resultado):
    nome = html.escape(resultado.get("nome") or "Perfil LinkedIn")
    headline = html.escape(resultado.get("headline") or "Experiencias e skills extraidas do LinkedIn")
    localizacao = html.escape(resultado.get("localizacao") or "")
    url_perfil = html.escape(resultado.get("url_perfil") or "")
    extraido_em = html.escape(resultado.get("extraido_em") or "")

    experiencias_html = renderizar_lista_experiencias(resultado.get("experiencias", []))
    skills_html = renderizar_skills(resultado.get("skills", []))

    return f"""<!doctype html>
<html lang="pt-BR">
<head>
    <meta charset="utf-8">
    <style>
        @page {{ size: A4; margin: 0; }}
        * {{ box-sizing: border-box; }}
        body {{
            margin: 0;
            color: #1f2933;
            font-family: Arial, Helvetica, sans-serif;
            background: #ffffff;
        }}
        .page {{
            display: grid;
            grid-template-columns: 34% 66%;
            min-height: 297mm;
        }}
        aside {{
            background: #111827;
            color: #f9fafb;
            padding: 34px 26px;
        }}
        main {{
            padding: 34px 38px;
        }}
        .avatar {{
            width: 74px;
            height: 74px;
            border: 2px solid #d1d5db;
            margin-bottom: 24px;
            display: grid;
            place-items: center;
            font-size: 28px;
            font-weight: 700;
            color: #111827;
            background: #f9fafb;
        }}
        h1 {{
            margin: 0;
            font-size: 30px;
            line-height: 1.08;
            letter-spacing: 0;
        }}
        .headline {{
            margin: 12px 0 24px;
            color: #d1d5db;
            font-size: 12px;
            line-height: 1.45;
            text-transform: uppercase;
        }}
        h2 {{
            margin: 0 0 16px;
            padding-bottom: 8px;
            border-bottom: 2px solid #111827;
            font-size: 15px;
            text-transform: uppercase;
            letter-spacing: 0;
        }}
        aside h2 {{
            border-color: #f9fafb;
            color: #f9fafb;
            margin-top: 28px;
        }}
        .meta {{
            margin: 0 0 10px;
            color: #d1d5db;
            font-size: 11px;
            line-height: 1.45;
            overflow-wrap: anywhere;
        }}
        .skills {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
        }}
        .skill {{
            border: 1px solid #6b7280;
            padding: 6px 8px;
            font-size: 10px;
            line-height: 1.2;
            color: #f9fafb;
        }}
        .experience {{
            break-inside: avoid;
            margin-bottom: 18px;
            padding-bottom: 14px;
            border-bottom: 1px solid #e5e7eb;
        }}
        .experience h3 {{
            margin: 0 0 5px;
            font-size: 15px;
            line-height: 1.25;
            color: #111827;
        }}
        .subtitle {{
            margin: 0 0 7px;
            color: #4b5563;
            font-size: 11px;
            font-weight: 700;
            line-height: 1.35;
        }}
        .description {{
            margin: 0;
            color: #374151;
            font-size: 11px;
            line-height: 1.45;
        }}
        .muted {{
            color: #6b7280;
            font-size: 11px;
        }}
        .dark {{
            color: #d1d5db;
        }}
        .footer {{
            margin-top: 28px;
            color: #9ca3af;
            font-size: 9px;
            line-height: 1.35;
        }}
    </style>
</head>
<body>
    <section class="page">
        <aside>
            <div class="avatar">{nome[:1].upper()}</div>
            <h1>{nome}</h1>
            <p class="headline">{headline}</p>

            <h2>Contato</h2>
            <p class="meta">{localizacao}</p>
            <p class="meta">{url_perfil}</p>

            <h2>Skills</h2>
            <div class="skills">{skills_html}</div>

            <p class="footer">Gerado automaticamente a partir das informacoes visiveis no LinkedIn em {extraido_em}.</p>
        </aside>
        <main>
            <h2>Experiencia Profissional</h2>
            {experiencias_html}
        </main>
    </section>
</body>
</html>"""


def gerar_pdf(resultado, pdf_path):
    html_pdf = montar_html_pdf(resultado)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1240, "height": 1754})
        page.set_content(html_pdf, wait_until="load")
        page.pdf(path=pdf_path, format="A4", print_background=True)
        browser.close()


def remover_duplicados(itens):
    resultado = []
    vistos = set()
    for item in itens:
        chave = item.lower()
        if chave and chave not in vistos:
            vistos.add(chave)
            resultado.append(item)
    return resultado


def abrir_e_extrair(page, url, nome_secao, max_scrolls, timeout_ms):
    print(f"Acessando {nome_secao}: {url}")
    page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
    aguardar_login_se_necessario(page, 0)
    page.wait_for_load_state("networkidle", timeout=timeout_ms)
    rolar_pagina(page, max_scrolls)
    return extrair_itens_da_pagina(page)


def salvar_resultado(resultado, output_dir, nome_json, nome_xlsx, nome_pdf):
    os.makedirs(output_dir, exist_ok=True)

    json_path = os.path.join(output_dir, nome_json)
    xlsx_path = os.path.join(output_dir, nome_xlsx)
    pdf_path = os.path.join(output_dir, nome_pdf)

    with open(json_path, "w", encoding="utf-8") as arquivo:
        json.dump(resultado, arquivo, ensure_ascii=False, indent=2)

    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        pd.DataFrame({"Experiencias": resultado["experiencias"]}).to_excel(
            writer, sheet_name="Experiencias", index=False
        )
        pd.DataFrame({"Skills": resultado["skills"]}).to_excel(
            writer, sheet_name="Skills", index=False
        )

    gerar_pdf(resultado, pdf_path)

    return json_path, xlsx_path, pdf_path


def extrair_perfil(url_perfil, config):
    url_perfil = validar_url_linkedin(url_perfil)
    url_experiencias = montar_url_detalhes(url_perfil, "experience")
    url_skills = montar_url_detalhes(url_perfil, "skills")

    profile_dir = expandir_caminho(config["LINKEDIN_PROFILE_DIR"])
    output_dir = expandir_caminho(config["LINKEDIN_OUTPUT_DIR"])
    headless = config_bool(config, "LINKEDIN_HEADLESS", False)
    timeout_ms = config_int(config, "LINKEDIN_TIMEOUT_MS", 45000)
    slow_mo_ms = config_int(config, "LINKEDIN_SLOW_MO_MS", 100)
    max_scrolls = config_int(config, "LINKEDIN_MAX_SCROLLS", 8)
    pause_login_seconds = config_int(config, "LINKEDIN_PAUSE_LOGIN_SECONDS", 90)

    os.makedirs(profile_dir, exist_ok=True)

    with sync_playwright() as playwright:
        context = playwright.chromium.launch_persistent_context(
            profile_dir,
            headless=headless,
            slow_mo=slow_mo_ms,
            viewport={"width": 1366, "height": 900},
        )
        page = context.new_page()

        try:
            page.goto(url_perfil, wait_until="domcontentloaded", timeout=timeout_ms)
            aguardar_login_se_necessario(page, pause_login_seconds, headless=headless)
            resumo_perfil = extrair_resumo_perfil(page)

            experiencias = abrir_e_extrair(
                page, url_experiencias, "experiencias", max_scrolls, timeout_ms
            )
            skills = abrir_e_extrair(page, url_skills, "skills", max_scrolls, timeout_ms)
        except PlaywrightTimeoutError as erro:
            raise RuntimeError(f"Tempo esgotado ao acessar o LinkedIn: {erro}") from erro
        finally:
            context.close()

    resultado = {
        "url_perfil": url_perfil,
        "extraido_em": datetime.now().isoformat(timespec="seconds"),
        **resumo_perfil,
        "experiencias": experiencias,
        "skills": skills,
    }

    return salvar_resultado(
        resultado,
        output_dir,
        config.get("LINKEDIN_OUTPUT_JSON", "linkedin_perfil_extraido.json"),
        config.get("LINKEDIN_OUTPUT_XLSX", "linkedin_perfil_extraido.xlsx"),
        config.get("LINKEDIN_OUTPUT_PDF", "linkedin_perfil_extraido.pdf"),
    )


def main():
    parser = argparse.ArgumentParser(
        description="Extrai experiencias e skills visiveis de um perfil autorizado do LinkedIn."
    )
    parser.add_argument("url", nargs="?", help="URL do perfil do LinkedIn.")
    parser.add_argument(
        "--env",
        default=ENV_FILE,
        help="Caminho do arquivo de configuracao. Padrao: .env-script",
    )
    args = parser.parse_args()

    config = carregar_env(args.env)
    url = args.url or config.get("LINKEDIN_PROFILE_URL", "").strip()
    if not url:
        url = input("Cole a URL do perfil do LinkedIn: ").strip()

    json_path, xlsx_path, pdf_path = extrair_perfil(url, config)

    print("\nExtracao finalizada.")
    print(f"JSON salvo em: {json_path}")
    print(f"Excel salvo em: {xlsx_path}")
    print(f"PDF salvo em: {pdf_path}")


if __name__ == "__main__":
    main()
