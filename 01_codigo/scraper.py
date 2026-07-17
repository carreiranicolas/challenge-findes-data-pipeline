from pathlib import Path
from bs4 import BeautifulSoup
import pandas as pd
from config import encontrar_pagina_html




def ler_pagina(caminho_arquivo: Path):

    with open(caminho_arquivo, encoding='utf-8') as fp:
        soup = BeautifulSoup(fp, 'html.parser')

    proximo_caminho = resolver_caminho_proxima(soup, caminho_arquivo)

    return soup, proximo_caminho


def resolver_caminho_proxima(soup: BeautifulSoup, caminho_atual: Path):
   

    tratamento_string = lambda string: string and 'próxima' in string.strip().lower()

    link = soup.find('a', string=tratamento_string)

    if link is None:
        return None

    href = link.get('href')

    return (caminho_atual.parent / href).resolve()


def extrair_dados(soup: BeautifulSoup) -> pd.DataFrame:
    tabela = soup.find('table')
    

    titulos = []
    for titulo in tabela.find_all('th'):

        texto_bruto = titulo.text.strip() if titulo.text else ''
        titulo_tratado = texto_bruto if texto_bruto else 'Untitled'
    
        titulos.append(titulo_tratado)

    trs = []
 
    for tr in tabela.find_all('tr'):

        if tr.find('th') == None:
            tds = tr.find_all('td')
        
            tds = [item.text.strip() if item.text else None for item in tds]
            trs.append(tds)
        
        else:
            continue

    dados = [titulos] + trs

    df = pd.DataFrame(dados[1:], columns=dados[0])

    return df



def coletar_todas_as_paginas() -> pd.DataFrame:
    caminho_atual = encontrar_pagina_html()
    dfs = []

    while caminho_atual != None:
        soup, proximo_caminho = ler_pagina(caminho_atual)

        df_pagina = extrair_dados(soup)

        df_pagina['Fonte'] = caminho_atual.name

        dfs.append(df_pagina)

        caminho_atual = proximo_caminho
    
    base_bruta = pd.concat(dfs, ignore_index=True)

    return base_bruta


    



