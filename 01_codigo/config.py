from pathlib import Path

# Arquivo responsável por centralizar configurações e caminhos
# utilizados ao longo do projeto.

BASE_URL = Path(__file__).resolve().parent.parent # Path(__file__) traz o caminho do arquivo.
# nesse caso, estamos trazendo o path do arquivo config.py, ai o .parent traz o caminho anterior
# ao arquivo config.py, que será o caminho da pasta 01_codigo e o .parent novamente irá trazer a 
# raiz do projeto

def encontrar_pagina_html(default: str = 'pagina_1.html') -> Path:

    '''
    Essa função serve para, com base no BASE_URL definido em config.py, encontrar
    o caminho do que passarmos como parametro. Por default, utilizamos pagina_1.html,
    porque é o que usamos para esse projeto
    
    '''
    

    path_arquivo = list(BASE_URL.rglob(default)) # o rglob irá, recursivamente, procurar
    # onde tem pagina_1.html a partir do caminho BASE_URL. # O list() converte o iterador retornado por 
    # rglob() em uma lista para que possamos verificar a quantidade de resultados e acessar o 
    # arquivo encontrado.
    

    if not path_arquivo:
        # Acontece se não encontrou nada relacionado a pagina_1.html
        raise FileNotFoundError(f'Nenhum arquivo encontrado com o padrão "{default}"')
        
    
    if len(path_arquivo) > 1:
        # Se encontrou mais de um arquivo com esse nome pagina_1.html
        raise ValueError(f'Mais de um arquivo encontrado com o padrão "{default}"')
        

    return path_arquivo[0] # Retorna o primeiro (e unico) caminho do arquivo que tem pagina_1.html


