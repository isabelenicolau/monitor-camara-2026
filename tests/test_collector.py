from src.collector import (
    coletar_proposicoes,
    coletar_todas_paginas, 
    base_url,
    header
)

def test_coletar_proposicoes_contrato():
    params = {
    'ano': 2026,
    'siglaTipo': ['PL', 'PLP', 'PEC'],
    'itens': 5
    }
    resultado = coletar_proposicoes(base_url, header, params=params)

    assert resultado['erro'] is None
    assert isinstance(resultado['dados'], list)
    assert len(resultado['dados']) == 5
    primeiro = resultado['dados'][0]
    for chave in ('id', 'siglaTipo', 'ano', 'ementa'):
        assert chave in primeiro
    assert isinstance(resultado['links'], list)


def test_coletar_todas_paginas_respeita_limite_e_filtro():
    resultado = coletar_todas_paginas(
        base_url,
        header,
        ano=2026,
        siglaTipo=['PL', 'PLP', 'PEC'],
        itens=5,
        max_paginas=2)

    assert len(resultado) == 10
    assert len({p['id'] for p in resultado}) == 10
    assert all(p['siglaTipo'] in {'PL', 'PLP', 'PEC'} for p in resultado)


def test_coletar_proposicoes_url_invalida_retorna_erro():
    url_invalida = 'https://dadosabertos.camara.leg.br/api/v2/endpoint-inexistente'
    resultado = coletar_proposicoes(
        url_invalida,
        header
    )

    assert resultado['dados'] == []
    assert resultado['links'] == []
    assert resultado['erro'] is not None
    assert 'Client Error' in resultado['erro']


