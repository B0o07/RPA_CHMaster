import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.action_chains import ActionChains 
from selenium.webdriver.common.keys import Keys 
from selenium.webdriver.chrome.options import Options 

# =======================================================
# 1. DADOS DE ENTRADA E CONFIGURAÇÃO
# =======================================================

# 1.1 Credenciais do usuário de automação (SUBSTITUIR ANTES DE EXECUTAR)
# Removido usuário e senha para segurança
CREDENCIAS = {
    "url_login": "https://prd2.webformat.com.br/wfmnet/login.aspx", 
    "usuario": "SEU_USUARIO_AQUI",  # << SUBSTITUIR ESTE VALOR ANTES DE RODAR
    "senha": "SUA_SENHA_AQUI",      # << SUBSTITUIR ESTE VALOR ANTES DE RODAR
}

# 1.2 Nomes de Arquivo e URL
ARQUIVO_USUARIOS_EXCEL = "dados_usuarios.xlsx" 
URL_GESTAO_USUARIOS_FINAL = "https://prd2.webformat.com.br/WFMNET/Usuarios.aspx"

# 1.3 Mapeamento de Colunas 
COLUNAS_OBRIGATORIAS = {
    'usuario_espelho': 'Usuário Espelho (Login para Pesquisa)', 
    'nome completo': 'Nome Sobrenome (Campo txtNome)', 
    'e-mail': 'E-mail (Campo txtEMail)', 
    'cargo': 'Cargo (Campo txtCargo - É obrigatório no formulário!)'
}

# 1.4 IDs dos Campos e Checkbox 
CAMPO_NOME_SOBRENOME_ID = "ctl00_ContentPlaceHolder1_txtNome" 
CAMPO_EMAIL_ID = "ctl00_ContentPlaceHolder1_txtEMail" 
CAMPO_CARGO_ID = "ctl00_ContentPlaceHolder1_txtCargo"
CAMPO_PESQUISA_ID = "ctl00_ContentPlaceHolder1_txtTermos" 
CHECKBOX_SSO_ID = "ctl00_ContentPlaceHolder1_loginSSO" 
# =======================================================

# ----------------------------------------------------------------
# 2. FUNÇÕES DE SUPORTE 
# ----------------------------------------------------------------

def ler_dados_usuarios_excel(arquivo_excel):
    """Lê os dados dos usuários de um arquivo Excel e valida os cabeçalhos."""
    try:
        df = pd.read_excel(arquivo_excel) 
    except (FileNotFoundError, ValueError) as e:
        print(f"INFO: Falha ao ler como Excel: {e}. Tentando ler como CSV.")
        try:
            df = pd.read_csv(arquivo_excel)
        except Exception as csv_e:
            print(f"ERRO: Falha ao ler como CSV. Erro: {csv_e}")
            return []
    
    df.columns = df.columns.str.strip().str.lower()
    missing_cols = [col for col in COLUNAS_OBRIGATORIAS.keys() if col not in df.columns]
    
    if missing_cols:
        print(f"ERRO CRÍTICO: Colunas obrigatórias faltando: {missing_cols}")
        return []
        
    for col in COLUNAS_OBRIGATORIAS.keys():
        df[col] = df[col].astype(str).str.strip().replace('None', '', regex=False).replace('nan', '', regex=False)
    
    print(f"INFO: {len(df)} linhas de dados lidas.")
    return df.to_dict('records')
    
def preencher_campo_modal_robust(driver, by_locator, valor, nome_campo):
    """Localiza o elemento, força o foco, limpa e digita o valor com pausa."""
    wait = WebDriverWait(driver, 15)
    
    try:
        elemento = wait.until(EC.visibility_of_element_located(by_locator))
        driver.execute_script("arguments[0].focus();", elemento)
        # Limpa o campo (Ctrl+A, Delete)
        ActionChains(driver).click(elemento).key_down(Keys.CONTROL).send_keys("a").key_up(Keys.CONTROL).send_keys(Keys.DELETE).perform()
        # Digita o novo valor
        ActionChains(driver).send_keys_to_element(elemento, str(valor)).perform()
        print(f"   -> Campo '{nome_campo}' preenchido com: {valor}")
        time.sleep(1) # PAUSA CRÍTICA
    except TimeoutException:
        print(f"   -> AVISO: Campo '{nome_campo}' não encontrado após 15s. Pulando.")
    except Exception as e:
        print(f"   -> ERRO ao preencher '{nome_campo}': {e}")


# ----------------------------------------------------------------
# 3. FUNÇÃO PRINCIPAL DE CRIAÇÃO DE USUÁRIO
# ----------------------------------------------------------------

def criar_usuario_chmaster_simples(dados_usuario, driver, wait):
    """Automatiza a criação de um ÚNICO usuário."""

    if not all(dados_usuario.get(k) for k in COLUNAS_OBRIGATORIAS.keys()):
        print("   -> FALHA: Linha de dados incompleta. Pulando.")
        return False

    USUARIO_ESPELHO = dados_usuario['usuario_espelho']
    NOME_SOBRENOME = dados_usuario['nome completo']
    EMAIL = dados_usuario['e-mail']
    CARGO = dados_usuario['cargo']
    
    print(f"\n======== PROCESSANDO USUÁRIO: {NOME_SOBRENOME} ========")
    
    try:
        # 1. Navegar de volta para a tela de Gestão de Usuários 
        driver.get(URL_GESTAO_USUARIOS_FINAL)
        wait.until(EC.element_to_be_clickable((By.ID, CAMPO_PESQUISA_ID)))

        # 2. Pesquisar e detalhar o usuário espelho
        campo_pesquisa = wait.until(EC.visibility_of_element_located((By.ID, CAMPO_PESQUISA_ID)))
        campo_pesquisa.clear() 
        campo_pesquisa.send_keys(USUARIO_ESPELHO)
        campo_pesquisa.send_keys(Keys.ENTER)
        
        detalhar_xpath = f"//td[text()='{USUARIO_ESPELHO}']/following-sibling::td//a[contains(text(), 'Detalhar')]"
        wait.until(EC.element_to_be_clickable((By.XPATH, detalhar_xpath))).click()
        
        # 3. Clicar em Replicar
        BOTAO_REPLICAR_XPATH = "//button[contains(text(), 'Replicar Usuário')] | //a[contains(text(), 'Replicar Usuário')]"
        wait.until(EC.element_to_be_clickable((By.XPATH, BOTAO_REPLICAR_XPATH))).click()
        time.sleep(4) # Pausa para carregamento do modal
        print("3. Clicou em Replicar. Iniciando preenchimento...")

        # 4. Preenchimento dos campos (Robusto)
        wait.until(EC.presence_of_element_located((By.ID, CAMPO_NOME_SOBRENOME_ID))) 
        
        preencher_campo_modal_robust(driver, (By.ID, CAMPO_NOME_SOBRENOME_ID), NOME_SOBRENOME, "Nome Sobrenome")
        preencher_campo_modal_robust(driver, (By.ID, CAMPO_EMAIL_ID), EMAIL, "Email")
        preencher_campo_modal_robust(driver, (By.ID, CAMPO_CARGO_ID), CARGO, "Cargo")
        
        # 5. Checkbox SSO 
        try:
            sso_checkbox = driver.find_element(By.ID, CHECKBOX_SSO_ID)
            wait.until(EC.element_to_be_clickable((By.ID, CHECKBOX_SSO_ID)))

            if not sso_checkbox.is_selected():
                sso_checkbox.click()
                print(f"   -> Checkbox 'Login SSO' clicado (ID: {CHECKBOX_SSO_ID}).")
            else:
                 print(f"   -> Checkbox 'Login SSO' já estava selecionado.")

        except Exception as e:
             print(f"   -> ERRO ao tentar clicar no Checkbox SSO: {e}")

        print("\nSUCESSO: Preenchimento dos campos obrigatórios concluído.")
        
        # 6. Parada Solicitada (bot não clica em confirmar)
        return True

    except Exception as e:
        print(f"\nERRO NA ETAPA DE CRIAÇÃO DO USUÁRIO {NOME_SOBRENOME}. Erro: {e}")
        driver.save_screenshot(f"erro_usuario_{NOME_SOBRENOME.replace(' ', '_')}.png")
        return False

# ----------------------------------------------------------------
# 4. FUNÇÃO DE EXECUÇÃO MULTIPLA (Loop e Login)
# ----------------------------------------------------------------

def executar_rpa_multiplos(credenciais):
    """Função principal para ler a planilha e iterar sobre os usuários."""
        
    usuarios_a_criar = ler_dados_usuarios_excel(ARQUIVO_USUARIOS_EXCEL)
    if not usuarios_a_criar:
        print("\nProcesso interrompido: Nenhuma informação de usuário válida para processar.")
        return

    # CONFIGURAÇÃO DE TELA CHEIA
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized") 
    
    # Inicializa o driver
    driver = webdriver.Chrome(options=chrome_options)
    wait = WebDriverWait(driver, 60)
    
    try:
        # Login
        driver.get(URL_GESTAO_USUARIOS_FINAL)
        
        USUARIO_ID = "ctl00_ContentPlaceHolder1_txtUserId"
        SENHA_ID = "ctl00_ContentPlaceHolder1_txtUserPw"
        BOTAO_SUBMIT_ID = "ctl00_ContentPlaceHolder1_btnEntrar"
        
        wait.until(EC.presence_of_element_located((By.ID, USUARIO_ID)))
        
        usuario_login = credenciais.get('usuario')
        senha_login = credenciais.get('senha')

        if usuario_login == "SEU_USUARIO_AQUI":
             print("\nERRO: Por favor, substitua 'SEU_USUARIO_AQUI' e 'SUA_SENHA_AQUI' pelas credenciais reais no código.")
             return
             
        print("1. Login detectado. Injetando credenciais...")
        driver.execute_script(f"document.getElementById('{USUARIO_ID}').value = '{usuario_login}';")
        driver.execute_script(f"document.getElementById('{SENHA_ID}').value = '{senha_login}';")
        driver.execute_script(f"document.getElementById('{BOTAO_SUBMIT_ID}').click();")
        
        wait.until(EC.element_to_be_clickable((By.ID, CAMPO_PESQUISA_ID)))
        print("SUCESSO: Login bem-sucedido.")
        
        # 2. Itera sobre cada usuário
        for i, usuario in enumerate(usuarios_a_criar):
            print(f"\n-- INICIANDO USUÁRIO {i+1} de {len(usuarios_a_criar)} --")
            criar_usuario_chmaster_simples(usuario, driver, wait)
            
            # >>>>> PARADA SOLICITADA <<<<<
            break 
            
            time.sleep(2) 

    except Exception as e:
        print(f"\nERRO CRÍTICO NO PROCESSO PRINCIPAL: {e}")
    finally:
        print("\nProcesso de RPA finalizado. Mantendo o navegador aberto por 15 segundos no último modal...")
        time.sleep(15) 
        driver.quit() 

# Execução da Função Principal
executar_rpa_multiplos(CREDENCIAS)