# Modelos e regras do sistema ferroviário Trilhos do Sul.

# Este módulo reexporta os modelos usados com mais frequência. Assim, exemplos
# e partes da aplicação podem importar ``CadastroViagens`` ou ``Viagem`` daqui,
# sem precisar conhecer em qual módulo interno cada classe foi definida.

from .pessoas import Atendente, Cliente, OperadorTrafego, Pessoa
from .viagens import Assento, CadastroViagens, ClasseViagem, Viagem, criar_viagem_demo

# __all__ documenta a interface pública do pacote e define o que será exposto
# por uma importação curinga (``from ferrovia import *``). Ao criar novos
# modelos para as próximas etapas, podemos decidir explicitamente se também
# devem fazer parte desta interface.
__all__ = [
    "Assento",
    "Atendente",
    "CadastroViagens",
    "ClasseViagem",
    "Cliente",
    "OperadorTrafego",
    "Pessoa",
    "Viagem",
    "criar_viagem_demo",
]

