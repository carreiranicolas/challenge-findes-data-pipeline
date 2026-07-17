import pandas as pd
from pathlib import Path


def identificar_duplicatas(df: pd.DataFrame, coluna_chave: str = 'ID') -> pd.DataFrame:
    """
    Retorna um DataFrame contendo apenas os registros que fazem parte
    de algum grupo duplicado, segundo a coluna_chave.
    """

    valores = df.duplicated(subset=coluna_chave, keep=False)

    df = df[valores]

    return df


def identificar_datas_invalidas(df: pd.DataFrame, coluna_data: str = 'Data', data_minima: str = '2026-03-01',
                                data_maxima: str = '2026-06-30'):
    """
    Retorna os registros cuja data não pôde ser interpretada
    no formato esperado (dd/mm/aaaa) ou que não tem intervalo válido.
    """

    df = df.copy()

    df['Data_corrigida'] = pd.to_datetime(df[coluna_data], format='%d/%m/%Y', errors='coerce')

    datas_fora_formato = (df['Data_corrigida'].isna())

    datas_invalidas = (df['Data_corrigida'] < data_minima) | (df['Data_corrigida'] > data_maxima)

    mascara = datas_fora_formato | datas_invalidas

    df = df[mascara]

    return df

def identificar_municipios_invalidos(df: pd.DataFrame, caminho_municipios_csv: Path,
                                       coluna_municipio: str = 'Município') -> pd.DataFrame:
    """
    Retorna os registros cujo município não consta na lista oficial
    do arquivo municipios_regioes.csv.
    """
    df = df.copy()

    municipios_oficiais = pd.read_csv(caminho_municipios_csv, sep=';')

    lista_valida = municipios_oficiais['municipio'].str.strip().str.lower()
    coluna_normalizada = df[coluna_municipio].str.strip().str.lower()

    mascara = ~coluna_normalizada.isin(lista_valida)

    return df[mascara]

def identificar_valores_invalidos(df: pd.DataFrame, coluna_valor: str = 'Investimento anunciado') -> pd.DataFrame:
    """
    Retorna os registros cujo valor de investimento está ausente,
    não numérico, zero, negativo, ou é um outlier extremo.
    """
    df = df.copy()

    valores_limpos = (
        df[coluna_valor]
        .str.replace('R$', '', regex=False)
        .str.strip()
        .str.replace('.', '', regex=False)   # remove separador de milhar
        .str.replace(',', '.', regex=False)  # vírgula decimal -> ponto
    )

    df['Valor_numerico'] = pd.to_numeric(valores_limpos, errors='coerce')

    nao_numerico = df['Valor_numerico'].isna()
    valor_nao_positivo = df['Valor_numerico'] <= 0


    mascara = nao_numerico | valor_nao_positivo 

    return df[mascara]


def identificar_campos_obrigatorios_ausentes(df: pd.DataFrame, colunas_obrigatorias: list) -> pd.DataFrame:
    """
    Retorna os registros que têm ao menos um dos campos obrigatórios ausente (nulo).
    """
    df = df.copy()

    mascara = df[colunas_obrigatorias].isna().any(axis=1)

    return df[mascara]




