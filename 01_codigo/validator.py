import pandas as pd
from pathlib import Path


def identificar_duplicatas(df: pd.DataFrame, coluna_chave: str = 'ID') -> pd.DataFrame:
    """
    Retorna um DataFrame contendo apenas os registros que fazem parte
    de algum grupo duplicado, segundo a coluna_chave.
    """

    valores = df.duplicated(subset=coluna_chave, keep=False) # Vai pegar o Dataframe que
    # passamos como argumento e identificar as duplicatas a partir da coluna chave que foi
    # passada. O argumento keep serve para..

    df = df[valores] # No final, filtra os valores obtidos no dataframe para retornar um
    # dataframe só com as duplicatas

    return df


def identificar_datas_invalidas(df: pd.DataFrame, coluna_data: str = 'Data', data_minima: str = '2026-03-01',
                                data_maxima: str = '2026-06-30'):
    """
    Retorna os registros cuja data não pôde ser interpretada
    no formato esperado (dd/mm/aaaa) ou que não tem intervalo válido.
    """

    df = df.copy() # Começa com o df.copy(), pois haverá modificação do dataframe original
    # (criação de coluna)

    df['Data_corrigida'] = pd.to_datetime(df[coluna_data], format='%d/%m/%Y', errors='coerce')
    # acima, cria uma coluna chamada Data_corrigida onde pega a coluna de data do dataframe
    # e faz a coerção para datetime a partir do formato d/m/A

    datas_fora_formato = (df['Data_corrigida'].isna())
    # Se ele não conseguir transformar a data (pois pode estar fora do formato que passamos), 
    # retornará um NaT, então vemos se tem algum valor NaT na coluna Data_corrigida e salvamos
    # os valores nessa variavel

    datas_invalidas = (df['Data_corrigida'] < data_minima) | (df['Data_corrigida'] > data_maxima)
    # Verificamos também se tem datas invalidas, ou seja, se tem datas fora do período dos arquivos.
    # Caso houver, salva os valores nesta variavel

    mascara = datas_fora_formato | datas_invalidas
    # Cria a mascara para realizar a filtragem no dataframe e obter um dataframe só com
    # as datas fora do formato ou invalidas

    df = df[mascara]

    return df

def identificar_municipios_invalidos(df: pd.DataFrame, caminho_municipios_csv: Path,
                                       coluna_municipio: str = 'Município') -> pd.DataFrame:
    """
    Retorna os registros cujo município não consta na lista oficial
    do arquivo municipios_regioes.csv.
    """
    df = df.copy() # Já começa criando uma copia do df, pois realizará alteração

    municipios_oficiais = pd.read_csv(caminho_municipios_csv, sep=';')
    # Lê o arquivo de municipios oficiais cadastrados

    lista_valida = municipios_oficiais['municipio'].str.strip().str.lower()
    # Pega a coluna de municipios do arquivo (gerando um Series) e trata ela

    coluna_normalizada = df[coluna_municipio].str.strip().str.lower()

    #Pega o dataframa, especificamente a coluna de municipios e realiza o tratamento
    # (o mesmo que foi feito para a coluna municipio do outro DF)

    mascara = ~coluna_normalizada.isin(lista_valida) # Se algum valor da coluna de municipios
    # do dataframe não tiver na lista de municipios validos, ele será retornado

    return df[mascara] # retorna o dataframe filtrando os valores onde existem municipios não
# validos, ou seja, que não estão na lista de municiipios validos

def identificar_valores_invalidos(df: pd.DataFrame, coluna_valor: str = 'Investimento anunciado') -> pd.DataFrame:
    """
    Retorna os registros cujo valor de investimento está ausente,
    não numérico, zero, negativo, ou é um outlier extremo.
    """
    df = df.copy() # Já começa criando uma copia do df, pois realizará alteração

    valores_limpos = (
        df[coluna_valor]
        .str.replace('R$', '', regex=False)
        .str.strip()
        .str.replace('.', '', regex=False)   # remove separador de milhar
        .str.replace(',', '.', regex=False)  # vírgula decimal -> ponto
    ) # pega a coluna com os valores numéricos do dataframe e faz o replace para que
    # os valores dessa coluna possam ser convertidos em numero, então tira o '.' e a virgula
    # do separador decimal é substituida por '.'. O regex=False significa que..

    df['Valor_numerico'] = pd.to_numeric(valores_limpos, errors='coerce')
    # Cria uma coluna de valor_numerico onde os valores que não forem convertidos em número viram
    # um NaN

    nao_numerico = df['Valor_numerico'].isna()
    #Pega todos os valores que não foram convertidos e salva em nao_numerico

    valor_nao_positivo = df['Valor_numerico'] <= 0
    # Filtra na coluna Valor_numerico aquilo que seja menor que zero, ou seja,
    # não é valido


    mascara = nao_numerico | valor_nao_positivo 

    # Cria uma mascara para filtrar apenas os valores que não são numericos ou que
    # não são positivos e retorna o dataframe filtrado

    return df[mascara]


def identificar_campos_obrigatorios_ausentes(df: pd.DataFrame, colunas_obrigatorias: list) -> pd.DataFrame:
    """
    Retorna os registros que têm ao menos um dos campos obrigatórios ausente (nulo).
    """
    df = df.copy()

    mascara = df[colunas_obrigatorias].isna().any(axis=1)
    # o .any(axis=1) análisa coluna a coluna

    return df[mascara]




