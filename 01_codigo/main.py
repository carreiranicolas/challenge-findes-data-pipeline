from pathlib import Path
from scraper import coletar_todas_as_paginas
from config import BASE_URL
from validator import (
    identificar_duplicatas,
    identificar_datas_invalidas,
    identificar_municipios_invalidos,
    identificar_valores_invalidos,
    identificar_campos_obrigatorios_ausentes,
)
from processor import tratar_base

DATA_DIR = BASE_URL / '02_dados' # Path para salvar as bases de dados
CAMINHO_CSV_MUNICIPIOS = BASE_URL / 'municipios_regioes.csv' # Path do arquivo de municipios que é
# usado de suporte

if __name__ == '__main__':

    # Primeiro coleta os dados das páginas .html e salva a base bruta em 02_dados
    base_bruta = coletar_todas_as_paginas()
    base_bruta.to_csv(DATA_DIR / 'base_bruta.csv', index=False)

    # Cria um dataframe com as situações abaixo
    duplicatas = identificar_duplicatas(base_bruta)
    datas_invalidas = identificar_datas_invalidas(base_bruta)
    municipios_invalidos = identificar_municipios_invalidos(base_bruta, CAMINHO_CSV_MUNICIPIOS)
    valores_invalidos = identificar_valores_invalidos(base_bruta)
    campos_ausentes = identificar_campos_obrigatorios_ausentes(base_bruta, ['Município', 'Data', 'Investimento anunciado'])


    # Realiza o tratamento
    base_tratada, base_exclusoes = tratar_base(base_bruta, CAMINHO_CSV_MUNICIPIOS)

    # Salva a base tratada e a base com as exclusões em 02_dados
    base_tratada.to_csv(DATA_DIR / 'base_tratada.csv', index=False)
    base_exclusoes.to_csv(DATA_DIR / 'base_exclusoes.csv', index=False)

    # Cria um .txt com as análises  na base (as 5 perguntas) 

    with open(BASE_URL / '03_resultado' / 'Analise.txt', 'w+', encoding='utf-8') as analise:

        '''
        Aqui é criado na pasta 03_resultado um arquivo .txt com as análises feitas na
        base de dados que foi coletada e tratada
        
        '''

        analise.write('RESPOSTAS DAS ANALISES\n\n\n')


        resposta_1 = ('1 - O valor total dos investimentos é:')

        mascara = ~base_tratada['excluir_dos_totais'] # Aqui, se for Status 'suspenso', o valor
        # é True em excluir_dos_totais, então negamos a coluna excluir_dos_totais, para filtrar
        # em seguida, só aquilo que não tem o Status 'suspenso'
       
        base_filtrada = base_tratada[mascara] 

        val_total_investimento = base_filtrada['Investimento anunciado'].sum() # Agrega o valor
        # total do investimento

        analise.write(f'{resposta_1} R$ {val_total_investimento: .2f}\n\n')



        resposta_2 = ('2 - Os municípios que concentram maior volume de investimentos são:')

        resposta_2_dados = (
            base_filtrada
            .groupby('Município')['Investimento anunciado']
            .sum()
            .sort_values(ascending=False) 
        ) # Faz um group by por Municipio da quantidade total de investimento anunciado

        analise.write(
            f'{resposta_2}\n{resposta_2_dados}\n\n'
        )



        resposta_3 = (
        
        "3 - Não foi possível responder a esta pergunta: nenhuma das fontes coletadas "
        "disponibiliza o campo 'Empresa'."
        )

        analise.write(f'{resposta_3}\n\n')

        resposta_4 = f"""4 - Inconsistências identificadas na base bruta:
        - Duplicatas: {len(duplicatas)} registros (ex: INV-009 com status divergente entre páginas)
        - Datas inválidas ou fora do intervalo mar-jun/2026: {len(datas_invalidas)} registros
        - Municípios não reconhecidos: {len(municipios_invalidos)} registros
        - Valores não numéricos, não positivos ou outliers: {len(valores_invalidos)} registros
        - Campos obrigatórios ausentes: {len(campos_ausentes)} registros"""
        
        analise.write(f'{resposta_4}\n\n')

        resposta_5 = """ 5- Recomenda-se validação manual antes da publicação para:
        - Registros com status 'Em análise' (aguardando confirmação oficial).
        - A ausência do campo 'Empresa' em todas as fontes — recomenda-se avaliar
        se essa informação pode ser obtida de outra fonte antes da publicação."""

        analise.write(f'{resposta_5}\n\n')