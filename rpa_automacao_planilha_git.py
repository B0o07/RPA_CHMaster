import pandas as pd
import os

# =======================================================
# DADOS DE USUÁRIOS DE TESTE E PLACEHOLDERS
# =======================================================

# 1. Usuários de Exemplo. PREENCHA OS CAMPOS ABAIXO com os dados reais.
# A coluna 'usuario_espelho' é usada pelo bot para encontrar um usuário existente para replicação.
dados_usuarios2 = [
    {
        "Nome Completo": "NOME COMPLETO DO NOVO USUÁRIO",
        "E-mail": "novo.email@empresa.com.br",
        "Telefone": "9999-0000",
        "Estabelecimento": "VALOR_ID_ESTABELECIMENTO (EX: 001 - MATRIZ)", 
        "usuario_espelho": "LOGIN_DO_USUARIO_MODELO", # Usuário existente com as permissões corretas
        "Login": "novo.login" 
    },

]

# Nome do arquivo de saída
NOME_ARQUIVO = "dados_usuarios2.xlsx"

# =======================================================
# 2. FUNÇÃO DE GERAÇÃO DO ARQUIVO
# =======================================================

def gerar_xlsx(dados, nome_arquivo):
    """
    Cria um DataFrame do Pandas a partir da lista de dicionários
    e salva o resultado no formato XLSX.
    """
    if not dados:
        print("\n❌ ERRO: Lista de dados de usuários está vazia. Processo interrompido.")
        return
        
    print(f"Iniciando a criação do arquivo: {nome_arquivo}")
    
    # Cria e salva o DataFrame
    df = pd.DataFrame(dados)
    
    try:
        # Usa o motor 'xlsxwriter' que é geralmente mais robusto
        df.to_excel(nome_arquivo, index=False, sheet_name='Usuarios')
        print(f"\n✅ Arquivo '{nome_arquivo}' criado com sucesso na pasta atual.")
        print(f"Instrução: Abra este arquivo e substitua os placeholders pelos dados reais dos usuários.")

    except ImportError:
        print("\n❌ ERRO: A biblioteca 'openpyxl' (ou 'xlsxwriter') não está instalada.")
        print("Para salvar como XLSX, você precisa instalar: pip install openpyxl")
    except Exception as e:
        print(f"\n❌ ERRO ao salvar o arquivo XLSX: {e}")

if __name__ == "__main__":
    gerar_xlsx(dados_usuarios2, NOME_ARQUIVO)