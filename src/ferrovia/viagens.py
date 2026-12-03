# Cadastro e disponibilidade das viagens da ferrovia.

# Uma viagem reúne rota, horários, assentos e tarifa. O cadastro controla
# quais viagens foram incluídas pelo setor de Tráfego.

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
import json
from pathlib import Path
from typing import Iterable, Mapping

from .pessoas import OperadorTrafego
from .tarifas import ESTRATEGIAS_TARIFA


class ClasseViagem(Enum):
    # Classes disponíveis para as viagens.
    ECONOMICA = "econômica"
    EXECUTIVA = "executiva"


@dataclass
class Assento:
    # Assento de uma viagem. Use reservar e liberar para mudar sua situação.

    identificacao: str
    classe: ClasseViagem
    _reservado: bool = False

    def __post_init__(self) -> None:
        self.identificacao = self.identificacao.strip()
        if not self.identificacao:
            raise ValueError("A identificação do assento é obrigatória.")
        if not isinstance(self.classe, ClasseViagem):
            raise ValueError("O assento deve pertencer a uma classe válida.")

    @property
    def disponivel(self) -> bool:
        return not self._reservado

    def reservar(self) -> None:
        if self._reservado:
            raise ValueError(f"O assento {self.identificacao} já está reservado.")
        self._reservado = True

    def liberar(self) -> None:
        if not self._reservado:
            raise ValueError(f"O assento {self.identificacao} já está disponível.")
        self._reservado = False

    def para_json(self) -> dict[str, str | bool]:
        return {
            "identificacao": self.identificacao,
            "classe": self.classe.value,
            "reservado": self._reservado,
        }

    @classmethod
    def de_json(cls, dados: Mapping[str, object]) -> "Assento":
        return cls(
            identificacao=str(dados["identificacao"]),
            classe=ClasseViagem(str(dados["classe"])),
            _reservado=bool(dados.get("reservado", False)),
        )


class Viagem:
    # Trecho ferroviário com horários, distância, tarifas e assentos.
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
        self.origem = self._texto_obrigatorio(origem, "Origem")
        self.destino = self._texto_obrigatorio(destino, "Destino")
        if self.origem.casefold() == self.destino.casefold():
            raise ValueError("A origem e o destino devem ser diferentes.")

        if not isinstance(partida, datetime) or not isinstance(chegada, datetime):
            raise ValueError("Partida e chegada devem ser datas e horários válidos.")
        if chegada <= partida:
            raise ValueError("A chegada deve ocorrer depois da partida.")
        if distancia_km <= 0:
            raise ValueError("A distância deve ser maior que zero.")

        self.partida = partida
        self.chegada = chegada
        self.distancia_km = float(distancia_km)
        self._tarifas = self._validar_tarifas(tarifas)
        self._assentos = tuple(assentos)
        self._validar_assentos(self._assentos)

    @staticmethod
    def _texto_obrigatorio(valor: str, campo: str) -> str:
        texto = valor.strip()
        if not texto:
            raise ValueError(f"{campo} é obrigatório.")
        return texto

    @staticmethod
    def _validar_tarifas(
        tarifas: Mapping[ClasseViagem, Decimal | int | str],
    ) -> dict[ClasseViagem, Decimal]:
        # Valida as tarifas cadastradas para esta viagem.
        if not tarifas:
            raise ValueError("Informe ao menos uma tarifa.")
        resultado: dict[ClasseViagem, Decimal] = {}
        for classe, valor in tarifas.items():
            if not isinstance(classe, ClasseViagem):
                raise ValueError("A tarifa deve corresponder a uma classe válida.")
            tarifa = Decimal(str(valor))
            if not tarifa.is_finite() or tarifa <= 0:
                raise ValueError("A tarifa deve ser um valor positivo e finito.")
            resultado[classe] = tarifa
        return resultado

    def _validar_assentos(self, assentos: tuple[Assento, ...]) -> None:
        # Confere se há assentos e se cada classe tem tarifa.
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
        return self._assentos

    @property
    def classes_disponiveis(self) -> tuple[ClasseViagem, ...]:
        return tuple(classe for classe in self._tarifas if self.quantidade_disponivel(classe))

    def tarifa(self, classe: ClasseViagem) -> Decimal:
        if classe not in self._tarifas:
            raise ValueError(f"A classe {classe.value} não está disponível nesta viagem.")
        return ESTRATEGIAS_TARIFA[classe.value].calcular(self.distancia_km)

    def assentos_disponiveis(self, classe: ClasseViagem) -> tuple[Assento, ...]:
        return tuple(
            assento
            for assento in self._assentos
            if assento.classe is classe and assento.disponivel
        )

    def quantidade_disponivel(self, classe: ClasseViagem) -> int:
        return len(self.assentos_disponiveis(classe))

    def para_json(self) -> dict[str, object]:
        # Converte a viagem para um dicionário que pode ser salvo em JSON.
        tarifas_json = {}
        for classe, valor in self._tarifas.items():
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
        # Cria uma viagem a partir dos dados lidos do JSON.
        tarifas_no_arquivo = dados["tarifas"]
        assentos_no_arquivo = dados["assentos"]
        if not isinstance(tarifas_no_arquivo, dict) or not isinstance(assentos_no_arquivo, list):
            raise ValueError("Tarifas ou assentos possuem formato inválido no JSON.")

        tarifas = {}
        for nome_classe, valor in tarifas_no_arquivo.items():
            classe = ClasseViagem(nome_classe)
            tarifas[classe] = valor

        assentos = []
        for dados_assento in assentos_no_arquivo:
            assento = Assento.de_json(dados_assento)
            assentos.append(assento)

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
    # Guarda as viagens e permite cadastro somente ao perfil de Tráfego.

    def __init__(self) -> None:
        self._viagens: list[Viagem] = []

    @property
    def viagens(self) -> tuple[Viagem, ...]:
        return tuple(self._viagens)

    def cadastrar(self, operador: OperadorTrafego, viagem: Viagem) -> None:
        if not isinstance(operador, OperadorTrafego):
            raise PermissionError("Somente o perfil de Tráfego pode cadastrar viagens.")
        if not isinstance(viagem, Viagem):
            raise TypeError("O cadastro exige um objeto Viagem válido.")
        self._viagens.append(viagem)

    def buscar(self, origem: str, destino: str, data: date) -> tuple[Viagem, ...]:
        # Retorna viagens diretas disponíveis na data informada.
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
        # Salva as viagens em um arquivo JSON.
        arquivo = Path(caminho)
        arquivo.parent.mkdir(parents=True, exist_ok=True)

        viagens_json = []
        for viagem in self._viagens:
            viagens_json.append(viagem.para_json())

        texto_json = json.dumps(viagens_json, ensure_ascii=False, indent=2)
        arquivo.write_text(texto_json + "\n", encoding="utf-8")

    def carregar_json(self, caminho: str | Path) -> None:
        # Carrega e valida as viagens de um arquivo JSON.
        arquivo = Path(caminho)
        texto_json = arquivo.read_text(encoding="utf-8")
        dados = json.loads(texto_json)
        if not isinstance(dados, list):
            raise ValueError("O arquivo JSON deve conter uma lista de viagens.")

        viagens = []
        for dados_viagem in dados:
            viagem = Viagem.de_json(dados_viagem)
            viagens.append(viagem)

        self._viagens = viagens


def criar_viagem_demo() -> Viagem:
    # Carrega a primeira viagem do arquivo de demonstração.
    caminho = Path(__file__).parent / "dados" / "viagens.json"
    cadastro = CadastroViagens()
    cadastro.carregar_json(caminho)
    if not cadastro.viagens:
        raise ValueError("O arquivo JSON de demonstração não contém viagens.")
    return cadastro.viagens[0]
