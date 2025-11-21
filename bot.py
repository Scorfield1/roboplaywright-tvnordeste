from playwright.sync_api import sync_playwright, TimeoutError as PWTimeoutError
import keyboard
from urllib.parse import quote
import time
from datetime import datetime
import re
import os  # <-- NOVO
from dotenv import load_dotenv  # <-- NOVO

# === CARREGAR VARIÁVEIS DO .env ===
load_dotenv()

# === CONFIGURAÇÕES ===
DDD = "81"  # DDD do WhatsApp

# URLs e usuários vêm do .env (NÃO deixe fixo no código)
WEBMIKROTIK_PORTO_URL = os.getenv("WEBMIKROTIK_PORTO_URL", "https://SEU_WEBMIKROTIK_PORTO")
WEBMIKROTIK_NSO_URL = os.getenv("WEBMIKROTIK_NSO_URL", "https://SEU_WEBMIKROTIK_NSO")

USUARIO_PORTO = os.getenv("USUARIO_PORTO", "SEU_USUARIO_PORTO")
SENHA_PORTO = os.getenv("SENHA_PORTO", "SUA_SENHA_PORTO")

USUARIO_NSO = os.getenv("USUARIO_NSO", "SEU_USUARIO_NSO")
SENHA_NSO = os.getenv("SENHA_NSO", "SUA_SENHA_NSO")

# === MENSAGEM BASE (não mutável) ===
MENSAGEM_BASE_TEMPLATE = '''
📢 *MENSAGEM AUTOMÁTICA*  
Olá, CLIENTE! Tudo bem?

Verificamos que sua mensalidade da *TV NORDESTE* STATUS

🗓️ *Vencimento:* Dia: VENCIMENTO  
💰 *Valor:* R$ VALOR

Pedimos a gentileza de realizar o pagamento o quanto antes!  
Se já efetuou o pagamento, por favor, *desconsidere esta mensagem*.

Qualquer dúvida, estamos à disposição!  
Atenciosamente,  
📺 *Equipe TV NORDESTE*
'''

# === FUNÇÕES AUXILIARES ===
def selecionar_opcao(page):
    print('[1] EMITIDA\n[2] VENCIDA')
    try:
        resposta = int(input('Digite a opção que deseja: '))
        if resposta == 1:
            page.locator(".x-menu.x-menu-floating.x-layer").last.locator('ul li span').nth(0).click()
        elif resposta == 2:
            page.locator(".x-menu.x-menu-floating.x-layer").last.locator('ul li span').nth(2).click()
        else:
            print('❌ Opção inválida')
    except ValueError:
        print('❌ Digite um número válido')
        raise

def login(page, usuario, senha):
    page.wait_for_selector('#usuario', timeout=15000)
    page.locator('#usuario').type(usuario, delay=100)
    page.locator('input[type="password"]').type(senha, delay=100)
    page.keyboard.press('Enter')

def nomes_porto(data_hora, nome, numero):
    with open('cliente_porto.txt', 'a', encoding='utf-8') as clientes:
        clientes.write(f'{data_hora}\n\nNome: {nome}\nNumero desatualizado: {numero}\n\n')

def nomes_nso(data_hora, nome, numero):
    with open('clienteso.txt', 'a', encoding='utf-8') as clientes:
        clientes.write(f'{data_hora}\n\nNome: {nome}\nNumero desatualizado: {numero}\n\n')

def selecionar_ano(page):
    page.locator("#anoInicialFiltroPagamentos").click()
    ano_atual = datetime.now().strftime('%Y')
    page.locator(f".x-layer.x-combo-list .x-combo-list-item:has-text('{ano_atual}')").click()
    page.locator('#anoFinalFiltroPagamentos').click()
    page.locator('.x-layer.x-combo-list').last.locator(f'.x-combo-list-item:has-text("{ano_atual}")').wait_for(state='visible')
    page.locator('.x-layer.x-combo-list').last.locator(f'.x-combo-list-item:has-text("{ano_atual}")').click()

def selecionar_dia(page):
    data_vencimento = input('📅 Dia do vencimento (ex.: 7): ').strip()
    page.locator('td.x-date-active:has(span)', has_text=data_vencimento).first.wait_for(timeout=5000)
    page.locator('td.x-date-active:has(span)', has_text=data_vencimento).first.click()
    print(f'Data selecionada 📅: {data_vencimento}')

def filtrar_mes(page):
    page.locator("#x-menu-el-ext-comp-1109 .x-btn-arrow button[type='button']").wait_for(state='visible')
    page.locator("#x-menu-el-ext-comp-1109 .x-btn-arrow button[type='button']").click()
    print('⚠️ Digite SOMENTE as 3 primeiras letras do mês (Jan, Fev, Mar...)')
    mes_vencimento = input('Mês: ').capitalize()[:3]
    print(f'Mês selecionado 📅: {mes_vencimento}')
    page.locator(f"#ext-gen421 tbody tr .x-date-mp-month a:has-text('{mes_vencimento}')").dblclick()
    time.sleep(1)

def filtrar_data(page):
    page.locator('.x-grid3-hd-inner.x-grid3-hd-7').wait_for(timeout=15000)
    page.hover('.x-grid3-hd-inner.x-grid3-hd-7')
    page.locator('.x-grid3-hd-inner.x-grid3-hd-7 a').click()
    page.locator('#x-menu-el-ext-comp-1341').wait_for()
    page.hover('#x-menu-el-ext-comp-1341')
    page.locator('#x-menu-el-ext-comp-1110').hover()

# === INÍCIO ===
with sync_playwright() as p:
    print('Iniciando programa ⌛')

    try:
        resposta = int(input('[1] PORTO DE GALINHAS\n[2] NOSSA SENHORA DO Ó\nQual sistema deseja: '))
    except ValueError:
        print('❌ NÚMERO INVÁLIDO!')
        raise SystemExit(1)

    navegador = None
    page = None

    try:
        if resposta == 1:
            navegador = p.chromium.launch_persistent_context(user_data_dir='sistema_porto', headless=False)
            page = navegador.new_page()
            page.goto(WEBMIKROTIK_PORTO_URL, wait_until='domcontentloaded')
            print('Sistema de PORTO DE GALINHAS ✅')
            login(page, USUARIO_PORTO, SENHA_PORTO)

        elif resposta == 2:
            navegador = p.chromium.launch_persistent_context(user_data_dir='sistema_nso', headless=False)
            page = navegador.new_page()
            page.goto(WEBMIKROTIK_NSO_URL, wait_until='domcontentloaded')
            print('Sistema de NOSSA SENHORA DO Ó ✅')
            login(page, USUARIO_NSO, SENHA_NSO)

        else:
            print('❌ Opção inválida')
            raise SystemExit(1)

        # Financeiro
        page.wait_for_selector("#ext-gen25", timeout=15000)
        page.locator("#ext-gen27").click()

        # Maximizar
        page.wait_for_selector('.x-tool.x-tool-maximize', timeout=15000)
        page.locator(".x-tool.x-tool-maximize").click()

        # Faturas
        time.sleep(2)
        page.locator(".x-btn-text.controle_faturas", has_text='Faturas').first.wait_for(timeout=15000)
        page.locator(".x-btn-text.controle_faturas", has_text='Faturas').first.click()

        # Filtros
        filtrar_data(page)
        filtrar_mes(page)
        selecionar_dia(page)
        selecionar_ano(page)

        # Mostrar 500 registros
        page.locator('#ext-gen356 input[type="text"]').fill('500')
        page.keyboard.press('Enter')
        page.wait_for_timeout(3000)

        total_clientes = page.locator('.x-grid-group-body .x-grid3-row').count()
        if total_clientes <= 0:
            print('Sem clientes para cobrança! ❌')
            raise SystemExit(0)

        # Reaplicar filtros
        page.hover('.x-grid3-hd-inner.x-grid3-hd-7')
        page.locator('.x-grid3-hd-inner.x-grid3-hd-7 a').click()
        page.hover("#x-menu-el-ext-comp-1336")
        page.locator('.x-menu.x-menu-floating.x-layer').last.locator('ul li').nth(20).click()

        # Filtro por status
        page.locator(".x-grid3-hd.x-grid3-cell.x-grid3-td-situacao").hover()
        page.locator(".x-grid3-hd.x-grid3-cell.x-grid3-td-situacao a").click()
        page.locator('#ext-gen378 .x-menu-list-item').last.hover()
        page.locator(".x-menu.x-menu-floating.x-layer").last.wait_for()
        selecionar_opcao(page)
        page.wait_for_timeout(3000)

        quantidade = page.locator('.x-grid3-row').count()
        total_enviados = 0
        total_naoenviados = 0

        for i in range(quantidade):
            linha = page.locator('.x-grid3-row').nth(i)
            nome = linha.locator('.x-grid3-td-idcliente_gerenciamento_faturas .x-grid3-cell-inner a').text_content()
            vencimento = linha.locator('.x-grid3-cell-inner.x-grid3-col-7').text_content()
            valor = linha.locator('.x-grid3-td-12 .x-grid3-cell-inner.x-grid3-col-12').text_content()
            numero = linha.locator('.x-grid3-cell-inner.x-grid3-col-36').text_content()

            # Extrai apenas os dígitos
            somente_numeros = ''.join(re.findall(r'\d+', numero))

            # Remove o DDD (primeiros 2 dígitos) e pega só os 8 finais
            ddd = somente_numeros[:2]
            numero_principal = somente_numeros[-8:]
            if not numero_principal:
                print(f'Cliente: {nome} sem numero registrado, pulando pro proximo.')
                continue

            resultado = f"55{ddd}9{numero_principal}"
            print(f'Cliente: {nome} encontrado, acessando WhatsApp com o numero: {resultado}')

            try:
                dias_atraso = (datetime.now().date() - datetime.strptime(vencimento, '%d/%m/%Y').date()).days
            except ValueError:
                print(f'❌ Data inválida para o cliente {nome}. Pulando...')
                page.keyboard.press('Escape')
                continue

            if dias_atraso > 0:
                status = f"venceu há {dias_atraso} dias!!"
            elif dias_atraso == 0:
                status = "vence HOJE!!"
            else:
                status = f"vence em {abs(dias_atraso)} dias!"

            msg = MENSAGEM_BASE_TEMPLATE
            if dias_atraso >= 9:
                msg = msg.replace('MENSAGEM AUTOMÁTICA', '*AVISO DE SUSPENSÃO DE SINAL*')

            mensagem = (
                msg.replace('CLIENTE', nome)
                  .replace('VALOR', valor)
                  .replace('VENCIMENTO', vencimento)
                  .replace('STATUS', status)
            )
            mensagem_codificada = quote(mensagem)

            # Enviar no WhatsApp
            aba_wpp = navegador.new_page()
            aba_wpp.goto(f'https://web.whatsapp.com/send?phone={resultado}&text={mensagem_codificada}')
            time.sleep(10)
            aba_wpp.keyboard.press('Enter')
            time.sleep(3)

            try:
                entregue = aba_wpp.locator('.message-out [data-icon="msg-dblcheck"]').count() > 0
                enviada = aba_wpp.locator('.message-out [data-icon="msg-check"]').count() > 0
                if entregue or enviada:
                    print('Mensagem enviada ✅')
                    total_enviados += 1
                else:
                    print('Mensagem não enviada ❌')
                    total_naoenviados += 1
                    data_hora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    if resposta == 1:
                        nomes_porto(data_hora, nome, numero)
                    elif resposta == 2:
                        nomes_nso(data_hora, nome, numero)
            except Exception as e:
                print(f'Erro ao checar status da mensagem: {e}')

            time.sleep(1.5)
            aba_wpp.close()
            page.keyboard.press('Escape')

        print("✅ Envio finalizado!")
        print(f'Não enviados: {total_naoenviados} ❌ | Enviados: {total_enviados} ✅')
        keyboard.wait("end")

    except PWTimeoutError as e:
        print(f'⏳ Timeout esperando elemento: {e}')
    except Exception as e:
        print(f'💥 Erro inesperado: {e}')
    finally:
        if navegador:
            try:
                navegador.close()
            except:
                pass
        print('Navegador fechado 🛑')
