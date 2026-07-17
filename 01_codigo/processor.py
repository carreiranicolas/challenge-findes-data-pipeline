import pandas as pd
from pathlib import Path


PRIORIDADE_STATUS = {'Confirmado': 3, 'Em análise': 2, 'Suspenso': 1}

def resolver_duplicatas(df: pd.DataFrame, coluna_chave: str = 'ID',
                          coluna_status: str = 'Status'):
    """
    Para cada grupo duplicado (mesma coluna_chave), mantém apenas o registro
    de maior prioridade de status. Retorna (df_tratado, df_excluidos).
    """
    df = df.copy()

    df['_prioridade'] = df[coluna_status].map(PRIORIDADE_STATUS).fillna(0)

    df_ordenado = df.sort_values(by='_prioridade', ascending=False)

    mascara_mantidos = ~df_ordenado.duplicated(subset=coluna_chave, keep='first')

    df_tratado = df_ordenado[mascara_mantidos].drop(columns='_prioridade')
    df_excluidos = df_ordenado[~mascara_mantidos].drop(columns='_prioridade').copy()
    df_excluidos['motivo_exclusao'] = 'duplicata - status desatualizado'

    return df_tratado, df_excluidos


def padronizar_municipio(df: pd.DataFrame, caminho_csv: Path,
                           coluna_municipio: str = 'Município') -> pd.DataFrame:
    """
    Substitui o valor da coluna município pelo nome oficial do CSV,
    fazendo correspondência normalizada (case/espaço-insensitive).
    """
    df = df.copy()

    municipios_oficiais = pd.read_csv(caminho_csv, sep=';')
    
    mapa = {
        nome.strip().lower(): nome.strip()
        for nome in municipios_oficiais['municipio']
    }

    chave_normalizada = df[coluna_municipio].str.strip().str.lower()
    df[coluna_municipio] = chave_normalizada.map(mapa).fillna(df[coluna_municipio])

    return df


def marcar_suspensos(df: pd.DataFrame, coluna_status: str = 'Status') -> pd.DataFrame:
    """
    Adiciona uma coluna booleana indicando se o registro deve ser
    excluído dos cálculos de totais (regra: status 'Suspenso').
    """
    df = df.copy()
    df['excluir_dos_totais'] = df[coluna_status].str.strip().str.lower() == 'suspenso'
    return df

def padronizar_valores_monetarios(df: pd.DataFrame, coluna_valor: str = 'Investimento anunciado') -> pd.DataFrame:
    """
    Converte a coluna de valor monetário (texto em formato brasileiro)
    para um tipo numérico (float), substituindo a coluna original.
    """
    df = df.copy()

    valores_limpos = (
        df[coluna_valor]
        .str.replace('R$', '', regex=False)
        .str.strip()
        .str.replace('.', '', regex=False)
        .str.replace(',', '.', regex=False)
    )

    df[coluna_valor] = pd.to_numeric(valores_limpos, errors='coerce')

    return df

def tratar_base(df: pd.DataFrame, caminho_csv: Path):
    df_tratado, df_duplicatas = resolver_duplicatas(df)
    df_tratado = padronizar_municipio(df_tratado, caminho_csv)
    df_tratado = padronizar_valores_monetarios(df_tratado)
    df_tratado = marcar_suspensos(df_tratado)

    df_exclusoes = df_duplicatas  

    return df_tratado, df_exclusoes


