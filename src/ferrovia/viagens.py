# Cadastro e disponibilidade das viagens da ferrovia.

# Este módulo reúne os conceitos necessários para a etapa de cadastro do projeto:
# uma viagem descreve rota, horários, tarifas e assentos, enquanto o cadastro
# mantém as viagens incluídas por um operador de Tráfego.

# As tarifas recebidas aqui são valores já definidos para a oferta. O cálculo
# automático a partir da distância e da classe será implementado depois, junto
# com as estratégias de tarifa (Strategy). Da mesma forma, este módulo ainda não
# realiza vendas nem associa assentos a passagens; ele apenas controla se cada
# assento está disponível ou reservado.

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
import json
from pathlib import Path
from typing import Iterable, Mapping

from .pessoas import OperadorTrafego


class ClasseViagem(Enum):
    # Classes oferecidas em uma viagem.

    # Um Enum limita a classe a uma destas opções conhecidas. Isso evita que
    # regras importantes dependam de textos livres que poderiam ser digitados
    # com acentos, maiúsculas ou grafias diferentes em lugares distintos do
    # programa.

    ECONOMICA = "econômica"
    EXECUTIVA = "executiva"


@dataclass
class Assento:
    # Lugar identificado em uma viagem, com disponibilidade controlada.

    # O dataclass cria automaticamente o inicializador e métodos úteis de
    # representação do objeto, pois um assento é principalmente um conjunto
    # pequeno de dados. A disponibilidade é o estado que muda durante o uso.

    # ``_reservado`` começa como falso. O sublinhado é uma convenção de Python
    # para indicar que esse atributo é interno: outros objetos devem consultar
    # ``disponivel`` e mudar o estado chamando ``reservar`` ou ``liberar``, em
    # vez de alterar o atributo diretamente. Essa é uma forma de encapsular a
    # regra que impede reservar duas vezes um mesmo assento.

    identificacao: str
    classe: ClasseViagem
    _reservado: bool = False

    def __post_init__(self) -> None:
        # O dataclass já criou os atributos quando este método é chamado.
        # Remover espaços nas pontas faz com que, por exemplo, " E01 " seja
        # armazenado de forma consistente como "E01".
        self.identificacao = self.identificacao.strip()
        if not self.identificacao:
            raise ValueError("A identificação do assento é obrigatória.")
        # Validar o Enum aqui evita que um assento seja criado com uma classe
        # arbitrária, como o texto livre "premium", que o sistema não conhece.
        if not isinstance(self.classe, ClasseViagem):
            raise ValueError("O assento deve pertencer a uma classe válida.")

    @property
    def disponivel(self) -> bool:
        #Expõe o estado de leitura sem oferecer alteração direta dele.
        return not self._reservado

    def reservar(self) -> None:
        #Marca o assento como ocupado, recusando uma reserva duplicada.
        if self._reservado:
            raise ValueError(f"O assento {self.identificacao} já está reservado.")
        self._reservado = True

    def liberar(self) -> None:
        # Libera um assento previamente reservado.

        # A verificação ajuda a revelar erros de fluxo, como tentar liberar um
        # assento duas vezes após um cancelamento.

        if not self._reservado:
            raise ValueError(f"O assento {self.identificacao} já está disponível.")
        self._reservado = False

    def para_json(self) -> dict[str, str | bool]:
        # Converte o assento para tipos que o formato JSON consegue gravar.
        return {
            "identificacao": self.identificacao,
            "classe": self.classe.value,
            "reservado": self._reservado,
        }

    @classmethod
    def de_json(cls, dados: Mapping[str, object]) -> "Assento":
        # Reconstrói um assento e seu estado a partir de um objeto JSON.
        return cls(
            identificacao=str(dados["identificacao"]),
            classe=ClasseViagem(str(dados["classe"])),
            _reservado=bool(dados.get("reservado", False)),
        )


class Viagem:
    # Oferta ferroviária com horários, tarifa e assentos por classe.

    # A classe agrupa os dados que precisam ser consultados juntos para oferecer
    # uma viagem. O construtor valida esses dados na criação do objeto para que
    # uma viagem inválida não entre no cadastro e cause problemas mais tarde.

    # ``Mapping`` aceita diferentes mapas de tarifas, e ``Iterable`` aceita
    # diferentes coleções de assentos. O construtor converte os assentos para
    # tupla depois de recebê-los, evitando que a lista original do chamador seja
    # usada para adicionar ou remover lugares sem passar pelas regras do objeto.
    
    def __init__(
        self,
        origem: str,
        destino: str,
        partida: datetime,
        chegada: datetime,
        distancia_km: float,
        tarifas: Mapping[ClasseViagem, Decimal | int | str],
        assentos: Iterable[Assento],
    ) -> None:
        # A origem e o destino são textos obrigatórios; também são comparados
        # sem diferenciar maiúsculas para evitar viagens como "Porto Alegre"
        # para "porto alegre".
        self.origem = self._texto_obrigatorio(origem, "Origem")
        self.destino = self._texto_obrigatorio(destino, "Destino")
        if self.origem.casefold() == self.destino.casefold():
            raise ValueError("A origem e o destino devem ser diferentes.")

        # A anotação datetime ajuda a documentar o formato esperado, e esta
        # verificação também protege chamadas feitas sem verificação estática.
        if not isinstance(partida, datetime) or not isinstance(chegada, datetime):
            raise ValueError("Partida e chegada devem ser datas e horários válidos.")
        # Uma chegada igual ou anterior à partida não forma uma viagem válida.
        if chegada <= partida:
            raise ValueError("A chegada deve ocorrer depois da partida.")
        # A distância é um dado necessário para regras de tarifa futuras e não
        # pode ser zero ou negativa. É mantida como número decimal de ponto
        # flutuante porque, nesta etapa, representa uma distância informativa,
        # não um valor monetário.
        if distancia_km <= 0:
            raise ValueError("A distância deve ser maior que zero.")

        self.partida = partida
        self.chegada = chegada
        self.distancia_km = float(distancia_km)
        # Tarifas e assentos ficam em atributos internos para que as consultas
        # passem pelos métodos da Viagem e para executar as validações abaixo.
        self._tarifas = self._validar_tarifas(tarifas)
        self._assentos = tuple(assentos)
        self._validar_assentos(self._assentos)

    @staticmethod
    def _texto_obrigatorio(valor: str, campo: str) -> str:
        #Retira espaços externos e rejeita texto vazio com mensagem clara.
        texto = valor.strip()
        if not texto:
            raise ValueError(f"{campo} é obrigatório.")
        return texto

    @staticmethod
    def _validar_tarifas(
        tarifas: Mapping[ClasseViagem, Decimal | int | str],
    ) -> dict[ClasseViagem, Decimal]:
        # Confere as tarifas e padroniza seus valores como Decimal.

        # ``Decimal`` é usado para dinheiro porque evita os erros de precisão
        # comuns em operações com ``float`` (por exemplo, somas que deveriam
        # resultar exatamente em centavos). Aceitamos inteiro ou texto também
        # para facilitar a criação dos dados, convertendo sempre por meio de
        # ``str`` antes de criar o Decimal.
        
        if not tarifas:
            raise ValueError("Informe ao menos uma tarifa.")
        resultado: dict[ClasseViagem, Decimal] = {}
        for classe, valor in tarifas.items():
            # Tanto a chave quanto o valor precisam fazer sentido para uma
            # oferta: classe conhecida e preço finito maior que zero.
            if not isinstance(classe, ClasseViagem):
                raise ValueError("A tarifa deve corresponder a uma classe válida.")
            tarifa = Decimal(str(valor))
            if not tarifa.is_finite() or tarifa <= 0:
                raise ValueError("A tarifa deve ser um valor positivo e finito.")
            resultado[classe] = tarifa
        return resultado

    def _validar_assentos(self, assentos: tuple[Assento, ...]) -> None:
        # Garante que a oferta tenha lugares válidos e tarifados.

        # Cada viagem precisa oferecer pelo menos um lugar. As identificações
        # não podem se repetir (a comparação ignora diferenças entre maiúsculas
        # e minúsculas), e toda classe presente nos assentos precisa ter uma
        # tarifa correspondente.

        if not assentos:
            raise ValueError("A viagem deve ter ao menos um assento.")
        identificacoes = [assento.identificacao.casefold() for assento in assentos]
        if len(identificacoes) != len(set(identificacoes)):
            raise ValueError("Não pode haver assentos duplicados na mesma viagem.")
        classes_com_assentos = {assento.classe for assento in assentos}
        if not classes_com_assentos.issubset(self._tarifas):
            raise ValueError("Cada classe com assentos deve ter uma tarifa cadastrada.")

    @property
    def assentos(self) -> tuple[Assento, ...]:
        # Devolve os assentos sem permitir substituir a coleção da viagem.

        # A tupla protege a estrutura da coleção contra inclusão e remoção
        # acidentais. Os próprios assentos continuam sendo objetos de domínio e
        # podem mudar de disponibilidade pelos métodos deles.
        
        return self._assentos

    @property
    def classes_disponiveis(self) -> tuple[ClasseViagem, ...]:
        #Lista somente as classes que ainda têm ao menos um lugar livre.
        return tuple(classe for classe in self._tarifas if self.quantidade_disponivel(classe))

    def tarifa(self, classe: ClasseViagem) -> Decimal:
        #Retorna a tarifa da classe ou informa que ela não foi ofertada.
        try:
            return self._tarifas[classe]
        except KeyError as erro:
            raise ValueError(f"A classe {classe.value} não está disponível nesta viagem.") from erro

    def assentos_disponiveis(self, classe: ClasseViagem) -> tuple[Assento, ...]:
        #Filtra os assentos da classe pedida que ainda podem ser reservados.
        return tuple(
            assento
            for assento in self._assentos
            if assento.classe is classe and assento.disponivel
        )

    def quantidade_disponivel(self, classe: ClasseViagem) -> int:
        #Conta os lugares livres daquela classe usando a mesma regra de filtro.
        return len(self.assentos_disponiveis(classe))

    def para_json(self) -> dict[str, object]:
        # Converte a viagem em dados serializáveis no JSON.

        # JSON não possui tipos nativos para datetime, Decimal ou Enum. Por isso,
        # datas são gravadas em ISO 8601, tarifas como texto decimal e classes
        # pelos valores definidos em ClasseViagem. Na leitura esses valores são
        # convertidos de volta para os tipos do domínio.
        
        tarifas_json = {}
        for classe, valor in self._tarifas.items():
            # O JSON guarda a classe como texto e o Decimal como texto para
            # manter exatamente os centavos, sem conversão para ponto flutuante.
            tarifas_json[classe.value] = str(valor)

        assentos_json = []
        for assento in self._assentos:
            assentos_json.append(assento.para_json())

        dados_viagem = {
            "origem": self.origem,
            "destino": self.destino,
            "partida": self.partida.isoformat(),
            "chegada": self.chegada.isoformat(),
            "distancia_km": self.distancia_km,
            "tarifas": tarifas_json,
            "assentos": assentos_json,
        }
        return dados_viagem

    @classmethod
    def de_json(cls, dados: Mapping[str, object]) -> "Viagem":
        # Reconstrói uma viagem a partir do dicionário lido do JSON.
        tarifas_no_arquivo = dados["tarifas"]
        assentos_no_arquivo = dados["assentos"]
        if not isinstance(tarifas_no_arquivo, dict) or not isinstance(assentos_no_arquivo, list):
            raise ValueError("Tarifas ou assentos possuem formato inválido no JSON.")

        # Converte cada nome de classe do arquivo (texto) para seu Enum Python.
        tarifas = {}
        for nome_classe, valor in tarifas_no_arquivo.items():
            classe = ClasseViagem(nome_classe)
            tarifas[classe] = valor

        # Faz a mesma conversão para assentos, preservando o estado reservado.
        assentos = []
        for dados_assento in assentos_no_arquivo:
            assento = Assento.de_json(dados_assento)
            assentos.append(assento)

        # Datas estão em ISO 8601 no JSON; fromisoformat devolve datetime.
        return cls(
            origem=dados["origem"],
            destino=dados["destino"],
            partida=datetime.fromisoformat(dados["partida"]),
            chegada=datetime.fromisoformat(dados["chegada"]),
            distancia_km=dados["distancia_km"],
            tarifas=tarifas,
            assentos=assentos,
        )


class CadastroViagens:
    # Mantém as viagens cadastradas pelo perfil de Tráfego.

    # Esta classe concentra a autorização do caso de uso de cadastro. Em vez de
    # qualquer parte do sistema acrescentar objetos diretamente à lista, deve
    # chamar ``cadastrar`` e informar quem está executando a operação. Assim a
    # regra de que apenas o perfil de Tráfego cadastra viagens fica num só lugar.
    

    def __init__(self) -> None:
        self._viagens: list[Viagem] = []

    @property
    def viagens(self) -> tuple[Viagem, ...]:
        # Fornece uma visão de leitura que não altera a lista interna.
        return tuple(self._viagens)

    def cadastrar(self, operador: OperadorTrafego, viagem: Viagem) -> None:
        # A autorização é checada antes da alteração do cadastro. Os outros
        # perfis (Cliente e Atendente) não podem usar esta operação.
        if not isinstance(operador, OperadorTrafego):
            raise PermissionError("Somente o perfil de Tráfego pode cadastrar viagens.")
        # Esta checagem detecta erro de programação ou chamada com dado errado,
        # mantendo a coleção do cadastro composta somente por Viagem.
        if not isinstance(viagem, Viagem):
            raise TypeError("O cadastro exige um objeto Viagem válido.")
        self._viagens.append(viagem)

    def buscar(self, origem: str, destino: str, data: date) -> tuple[Viagem, ...]:
        # Busca somente ofertas diretas entre as cidades e na data informada.

        # Como o cadastro guarda cada oferta com origem e destino próprios,
        # comparar esses campos evita apresentar uma viagem de conexão como se
        # fosse direta. A busca ignora maiúsculas e espaços externos nos nomes.
        origem_busca = Viagem._texto_obrigatorio(origem, "Origem").casefold()
        destino_busca = Viagem._texto_obrigatorio(destino, "Destino").casefold()
        if origem_busca == destino_busca:
            raise ValueError("A origem e o destino devem ser diferentes.")
        if not isinstance(data, date) or isinstance(data, datetime):
            raise ValueError("A data da busca deve ser informada como uma data válida.")

        resultados = [
            viagem
            for viagem in self._viagens
            if viagem.origem.casefold() == origem_busca
            and viagem.destino.casefold() == destino_busca
            and viagem.partida.date() == data
            and any(assento.disponivel for assento in viagem.assentos)
        ]
        resultados.sort(key=lambda viagem: viagem.partida)
        return tuple(resultados)

    def salvar_json(self, caminho: str | Path) -> None:
        # Grava as viagens atuais em JSON UTF-8, preservando acentos.

        # O caminho é recebido como argumento para que o mesmo cadastro possa
        # salvar em um arquivo de demonstração, em outro arquivo ou em um local
        # temporário durante o desenvolvimento.
        
        arquivo = Path(caminho)
        # Cria as pastas do caminho, se necessário. exist_ok evita erro quando
        # elas já existem.
        arquivo.parent.mkdir(parents=True, exist_ok=True)

        viagens_json = []
        for viagem in self._viagens:
            viagens_json.append(viagem.para_json())

        # indent deixa o arquivo fácil de ler e editar manualmente. UTF-8 e
        # ensure_ascii=False mantêm caracteres como ã e ç legíveis.
        texto_json = json.dumps(viagens_json, ensure_ascii=False, indent=2)
        arquivo.write_text(texto_json + "\n", encoding="utf-8")

    def carregar_json(self, caminho: str | Path) -> None:
        # Carrega viagens de um JSON e as valida ao reconstruir os objetos.

        # A lista existente só é substituída depois que todas as viagens foram
        # convertidas com sucesso. Assim, um arquivo inválido não deixa o cadastro
        # parcialmente carregado.
        
        arquivo = Path(caminho)
        texto_json = arquivo.read_text(encoding="utf-8")
        dados = json.loads(texto_json)
        if not isinstance(dados, list):
            raise ValueError("O arquivo JSON deve conter uma lista de viagens.")

        viagens = []
        for dados_viagem in dados:
            viagem = Viagem.de_json(dados_viagem)
            viagens.append(viagem)

        # Só troca a lista depois de converter tudo. Se houver erro em uma
        # viagem, o cadastro atual permanece intacto.
        self._viagens = viagens


def criar_viagem_demo() -> Viagem:
    # Cria uma viagem fictícia para demonstração do cadastro e da oferta.

    # Os dados são inventados e servem apenas para facilitar uma demonstração
    # manual. A função retorna a viagem; ela não escolhe um operador nem a
    # cadastra automaticamente, pois a autorização deve ocorrer explicitamente
    # por meio de ``CadastroViagens.cadastrar``.
    

    caminho = Path(__file__).parent / "dados" / "viagens.json"
    cadastro = CadastroViagens()
    cadastro.carregar_json(caminho)
    if not cadastro.viagens:
        raise ValueError("O arquivo JSON de demonstração não contém viagens.")
    return cadastro.viagens[0]
