from pathlib import Path

BASE_URL = Path(__file__).resolve().parent.parent 

def encontrar_pagina_html(default: str = 'pagina_1.html') -> Path:
    

    path_arquivo = list(BASE_URL.rglob(default))

    

    if not path_arquivo:
        raise FileNotFoundError(f'Nenhum arquivo encontrado com o padrão "{default}"')
        
    
    if len(path_arquivo) > 1:
        raise ValueError(f'Mais de um arquivo encontrado com o padrão "{default}"')
        

    return path_arquivo[0]


