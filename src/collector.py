import requests
import time
import json

base_url = 'https://dadosabertos.camara.leg.br/api/v2/proposicoes'
header = {'Accept': 'application/json'}


def coletar_proposicoes(base_url, header, params=None):    
    

        try:    
            response = requests.get(
                base_url,
                params= params,
                headers= header,
                timeout=10)
            
        
            response.raise_for_status()
            dados = response.json()
            
        except (requests.RequestException, ValueError) as erro:

            resultado = {
                 'dados': [],
                 'links': [],
                 'erro': str(erro)
            }

            return resultado

        if 'dados' not in dados:
            resultado = {
                'dados': [],
                'links': [],
                'erro': 'Estrutura inválida: campo dados ausente'
            }

        elif not isinstance (dados['dados'], list):
            resultado = {
                'dados': [],
                'links': [],
                'erro': 'Estrutura inválida: não é uma lista'
            }

        else:
            proposicoes = dados.get('dados', [])

            resultado = {
                'dados': proposicoes,
                'links': dados.get('links', []),
                'erro': None
            }

        return resultado

def coletar_todas_paginas(base_url, header, ano=None, siglaTipo=None, itens=None, max_paginas=None):
    todas_proposicoes = []
    proxima_pagina = base_url
    pagina_atual = 0
    params_atuais = {
            'ano' : ano,
            'siglaTipo' : siglaTipo,
            'itens' : itens,
        }
    
    while proxima_pagina and (max_paginas is None or pagina_atual < max_paginas):

        resultado = coletar_proposicoes(proxima_pagina, header, params_atuais)
        
        if resultado['erro']:
            print('Erro')
    
            break
    
        todas_proposicoes.extend(resultado['dados'])
        pagina_atual +=1
        params_atuais = None        
        proxima_pagina = None
    
        for link in resultado['links']:
            if link['rel'] == 'next':
                proxima_pagina = link['href']

        time.sleep(0.3)

    return todas_proposicoes


if __name__ ==  '__main__':
    resultado = coletar_todas_paginas(
        base_url,
        header,
        ano=2026,
        siglaTipo=['PL', 'PLP', 'PEC'],
        itens = 100,
        max_paginas=2
    )

    print('Total coletado:', len(resultado))
    print('IDs únicos:', len({p['id'] for p in resultado}))
    print('Tipos encontrados:', {p['siglaTipo'] for p in resultado})

    with open('data/raw_sample.json', 'w', encoding='utf-8') as arquivo:
        json.dump(resultado, arquivo, ensure_ascii=False, indent=2)

    print('Arquivo salvo com sucesso!')