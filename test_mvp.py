from security import gerar_hash_senha, verificar_senha

def test_hash_senha():
    h = gerar_hash_senha('TesteGil2026')
    assert h != 'TesteGil2026'
    assert verificar_senha('TesteGil2026', h) is True
