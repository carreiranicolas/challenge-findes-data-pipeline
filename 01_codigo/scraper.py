from pathlib import Path
from bs4 import BeautifulSoup
import pandas as pd
from config import encontrar_pagina_html

# Esse arquivo é responsável pela definição das funções que serão responsáveis pelo scrapping
# das informações nas páginas html




def ler_pagina(caminho_arquivo: Path):

    '''
    
    Recebe como parâmetro o caminho do arquivo .html e faz a leitura dele utilizando o 
    BeautifoulSoup. 
    
    No fim, é retornado o "soup" do arquivo, que é basicamente o arquivo lido pelo BeautifouSoup 
    e transformado em sua instancia. Além disso, é retornado também o próximo caminho, que é 
    coletado a partir da extração feita pela função resolver_caminho_proxima ao receber o "soup" 
    do arquivo e o seu caminho.

    Lembre que cada página .html tem a tabela e terá o link para para a próxima (exceto se for a última página)
    
    '''

    with open(caminho_arquivo, encoding='utf-8') as fp: # Realiza a leitura do arquivo
        soup = BeautifulSoup(fp, 'html.parser') # Utiliza o BeautifulSoup para converter 
        # a leitura do arquivo em um tipo BeautifulSoup

    proximo_caminho = resolver_caminho_proxima(soup, caminho_arquivo) #Encontra o proximo caminho
    # (do proximo arquivo .html) utilizando a função receber_caminho_proxima, que recebe o soup e 
    # o caminho do arquivo


    return soup, proximo_caminho


def resolver_caminho_proxima(soup: BeautifulSoup, caminho_atual: Path):

    '''
    Encontra o caminho dá próxima página .html a ser lida

    Para fazer isso, irá procurar na página pela tag html "a" que tenha o texto "próxima".
    Se não encontrar (é o caso de ser a última página) irá retornar None. Caso encontre, irá
    pegar o atributo href (que contém o link) e irá encontrar o caminho do próximo arquivo .html
    a partir da associação entre o path de onde estava o caminho .html atual e o nome do próximo 
    arquivo que foi coletado em href 
    
    '''
   

    tratamento_string = lambda string: string and 'próxima' in string.strip().lower() # Função lambda
    # que recebe o texto (a string) da tag "a" e se ela não for vazia tiver "próxima" contida nela
    # retorna True 

    link = soup.find('a', string=tratamento_string) # Vai encontrar a tag "a" baseada na função
    # tratamento_string. Isso é feito porque se tiverem várias tags "a" na página, ele vai passar por cada uma e 
    # só será coletada aquela que atende a condição (tenha "pŕoxima") no nome

    if link is None:
        return None # Se não encontrou nenhuma tag com o texto "próxima", retorna None (pode ser o caso da última pagina HTML)

    href = link.get('href') # Se encontrou, coleta o atributo href dele (no nosso caso, 
    # armazena o nome do arquivo)

    return (caminho_atual.parent / href).resolve() # Pega o path do caminho do arquivo atual,
    # que foi recebido como parametro e usa o .parent (ou seja, se o path do arquivo atual
    # for /Desktop/projeto/arquivos/pagina_1.html, ele pegará o /Desktop/projeto/arquivos) e
    # concatena com o nome do arquivo próximo arquivo, que foi coletado no href, ficando:
    # /Desktop/projeto/arquivos/pagina_2.html e irá retornar isso


def extrair_dados(soup: BeautifulSoup) -> pd.DataFrame:

    '''
    Irá coletar os dados de cada arquivo .html e retornar em um DataFrame

    Para fazer isso, encontra a tabela a partir da tag table, depois encontra os th da tabela
    (ou seja, os titulos), depois os td (ou seja, os dados) e então junta tudo

    '''

    tabela = soup.find('table') # Primeiro busca a tag tabela

    # lembrando, a estrutura de uma tabela em html normalmente é:

    # <table>
        #<thead>
            #<tr>
                #<th> Titulo </th>

            #</tr>

        #</thead>


        # <tbody>

            # <tr>
                #<td> Dado </td>

            # </tr>

        # </tbody>


    # </table>

    #OBS: Só que lembrando que nem sempre temos thead ou tbody, por exemplo, então usamos th
    

    titulos = []
    for titulo in tabela.find_all('th'): # Procura todos os th

        # Para cada th, iremos extrair seu texto, trata-lo e então adiciona-lo na lista titulos

        texto_bruto = titulo.text.strip() if titulo.text else '' # Se houver texto (ou seja, se
        # não for uma string vazia, pega o texto do th e faz o strip, se não retorna a string vazia mesmo)

        titulo_tratado = texto_bruto if texto_bruto else 'Untitled' # Se for uma string vazia,
        # substitui cor 'Untitled' se não, guarda o texto tratado (com strip)
    
        titulos.append(titulo_tratado) # adiciona o texto tratado do titulo na lista de titulos

    trs = []
 
    for tr in tabela.find_all('tr'):

        # Para cada tr, iremos pegar os tds, tratar seu texto e adicionar os tds dessa tr
        # na lista de trs (lembrando, tr = table row)

        if tr.find('th') == None: # Se não encontrar th, significa que aquela tr tem tds dentro
            # ou seja, não é de titulo
            
            tds = tr.find_all('td') # Encontra todos os td daquela tr. Lembrando que find_all
            # retorna lista
        
            tds = [item.text.strip() if item.text else None for item in tds] # Vai iterar todos
            # os textos dos tds encontrados para aquela tr e tratar. Se o texto tiver nulo, 
            # preenche com None

            trs.append(tds) # Salva os tds daquela tr na lista de trs
        
        else: # Se encontrar th naquela tr, significa que é uma tr de titulos, mas já
            # cuidamos de titulos anteriormente, então ignoramos
            continue

    dados = [titulos] + trs # Juntamos a lista de titulos com a lista de trs, então será algo assim:

    # [titulo] --> ['Coluna1', 'Coluna2', 'Coluna3' ...]

    # trs -->  [[dado_coluna1, dado_coluna2, dado_coluna3...], ...]

    # dados --> [['Coluna1', 'Coluna2', 'Coluna3' ...], [dado_coluna1, dado_coluna2, dado_coluna3...], ... ]

    df = pd.DataFrame(dados[1:], columns=dados[0]) # Transforma em dataframe, ai os dados
    # serão aquilo a partir do elemento 1 (pois o elemento 0 são os titulos) e o columns= será
    # o primeiro elemento (0), pois são os titulos

    return df # Depois de criado o df, retorna aqui



def coletar_todas_as_paginas() -> pd.DataFrame:

    '''
    Une todas as funções criadas para fazer o scrapp em uma só. É responsável por,
    após a extração dos dados de todas as páginas, unir tudo em um dataframe só

    Começa encontrando a primeira página .html a partir da função vinda de config.py,
    depois irá ler as próximas páginas .html enquanto a variavel caminho_atual for diferente
    de None. Acontece que no fim de cada iteração, a variavel caminho_atual é atribuuída como
    o valor da variavel próximo_caminho, permitindo que isso seja possível 
    
    '''

    caminho_atual = encontrar_pagina_html() # A partir da função vinda de config.py,
    # pega o path do primeiro arquivo .html
    dfs = []

    while caminho_atual != None: 
        soup, proximo_caminho = ler_pagina(caminho_atual) # coleta o soup e o proximo_caminho
        

        df_pagina = extrair_dados(soup) # passa o soup para extração dos dados daquela página 

        df_pagina['Fonte'] = caminho_atual.name # cria a coluna Fonte para guardar, a partir de
        # path.name (que pega a última parte do caminho, que no nosso caso é o nome do .html), 
        # de onde veio aqueles dados

        dfs.append(df_pagina) # guarda o df referente aquela página em uma lista de dfs

        caminho_atual = proximo_caminho # reatribui a variavel caminho_atual para o valor de 
        # proximo_caminho
    
    base_bruta = pd.concat(dfs, ignore_index=True) # Após ler todas as páginas junta todos
    # os dfs em um só

    return base_bruta


    



