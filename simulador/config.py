"""Configurações do simulador: caminhos, extensões e perfis de ataque.

Tudo que pode mudar entre experimentos fica aqui, num lugar só.
"""

from pathlib import Path

# Única pasta em que o simulador pode mexer
PASTA_TESTES = Path.home() / "sandbox_ransomware"

# Raiz do repositório (a pasta acima de simulador/)
RAIZ_PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO_CHAVE = RAIZ_PROJETO / "simulador" / "chave.key"
PASTA_DADOS = RAIZ_PROJETO / "dados"

EXTENSAO_CIFRADO = ".cifrado"
EXTENSAO_TEMPORARIA = ".tmp"

# Caminhos que nunca podem ser alvo, mesmo que alguém altere PASTA_TESTES
DIRETORIOS_PROIBIDOS = {
    Path("/"), Path("/bin"), Path("/boot"), Path("/dev"), Path("/etc"),
    Path("/home"), Path("/lib"), Path("/lib64"), Path("/media"), Path("/mnt"),
    Path("/opt"), Path("/proc"), Path("/root"), Path("/run"), Path("/sbin"),
    Path("/srv"), Path("/sys"), Path("/tmp"), Path("/usr"), Path("/var"),
    Path.home(),
}

# Pausa entre arquivos em cada perfil de ataque (segundos)
PAUSA_POR_PERFIL = {"rapido": 0.0, "lento": 1.0}
