# Emissão de passagens após aprovação do pagamento simulado.

from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from enum import Enum

from .pessoas import Atendente, Cliente
from .viagens import Assento, ClasseViagem, Viagem


class ResultadoPagamento(Enum):
    APROVADO = "aprovado"
    RECUSADO = "recusado"


class EstadoPassagem(Enum):
    EMITIDA = "emitida"
    CANCELADA = "cancelada"
    REMARCADA = "remarcada"


@dataclass(frozen=True)
class Pagamento:
    valor: Decimal
    resultado: ResultadoPagamento


@dataclass(frozen=True)
class AjusteRemarcacao:
    # Diferença simulada entre a passagem antiga e a nova.

    diferenca: Decimal
    resultado: ResultadoPagamento

    @property
    def operacao(self) -> str:
        if self.diferenca > 0:
            return "cobrança adicional"
        if self.diferenca < 0:
            return "crédito"
        return "sem diferença"


class Passagem:
    # Passagem emitida para um cliente e um assento reservado.

    def __init__(self, cliente: Cliente, viagem: Viagem, assento: Assento, pagamento: Pagamento) -> None:
        self.cliente = cliente
        self.viagem = viagem
        self.assento = assento
        self.classe = assento.classe
        self.valor = pagamento.valor
        self.pagamento = pagamento
        self.estado = EstadoPassagem.EMITIDA
        self.reembolso: Pagamento | None = None
        self.ajuste_remarcacao: AjusteRemarcacao | None = None
        self.substituida_por: Passagem | None = None


class VendaPassagens:
    # Coordena a venda, a simulação de pagamento e a emissão.

    def __init__(self) -> None:
        self._passagens: list[Passagem] = []

    @property
    def passagens(self) -> tuple[Passagem, ...]:
        return tuple(self._passagens)

    def consultar_cliente(self, cliente: Cliente) -> tuple[Passagem, ...]:
        if not isinstance(cliente, Cliente):
            raise TypeError("A consulta exige um cliente válido.")
        return tuple(p for p in self._passagens if p.cliente.documento == cliente.documento)

    def consultar_atendente(self, atendente: Atendente) -> tuple[Passagem, ...]:
        if not isinstance(atendente, Atendente):
            raise PermissionError("Somente o perfil de Atendente pode consultar todas as passagens.")
        return self.passagens

    def cancelar(
        self,
        passagem: Passagem,
        solicitante: Cliente | Atendente,
        agora: datetime | None = None,
    ) -> Pagamento:
        if passagem not in self._passagens:
            raise ValueError("A passagem não pertence a este cadastro de vendas.")
        if isinstance(solicitante, Cliente):
            if solicitante.documento != passagem.cliente.documento:
                raise PermissionError("O cliente só pode cancelar as próprias passagens.")
        elif not isinstance(solicitante, Atendente):
            raise PermissionError("Somente o titular ou um Atendente pode cancelar.")
        if passagem.estado is not EstadoPassagem.EMITIDA:
            raise ValueError("Somente passagens emitidas podem ser canceladas.")
        instante = agora or datetime.now(passagem.viagem.partida.tzinfo)
        if instante.tzinfo != passagem.viagem.partida.tzinfo:
            raise ValueError("O horário atual e a partida devem usar o mesmo fuso horário.")
        if passagem.viagem.partida - instante < timedelta(hours=12):
            raise ValueError("Cancelamentos exigem pelo menos 12 horas antes da partida.")
        passagem.assento.liberar()
        passagem.estado = EstadoPassagem.CANCELADA
        passagem.reembolso = Pagamento(passagem.valor, ResultadoPagamento.APROVADO)
        return passagem.reembolso

    def remarcar(
        self,
        atendente: Atendente,
        passagem: Passagem,
        nova_viagem: Viagem,
        nova_classe: ClasseViagem,
        identificacao_assento: str,
        pagamento_aprovado: bool = True,
        agora: datetime | None = None,
    ) -> Passagem:
        # Substitui uma passagem emitida por outra e registra o ajuste.
        if not isinstance(atendente, Atendente):
            raise PermissionError("Somente o perfil de Atendente pode remarcar passagens.")
        if passagem not in self._passagens:
            raise ValueError("A passagem não pertence a este cadastro de vendas.")
        if passagem.estado is not EstadoPassagem.EMITIDA:
            raise ValueError("Somente passagens emitidas podem ser remarcadas.")
        if not isinstance(nova_viagem, Viagem) or not isinstance(nova_classe, ClasseViagem):
            raise TypeError("Informe uma viagem e uma classe válidas.")
        instante = agora or datetime.now(passagem.viagem.partida.tzinfo)
        if instante.tzinfo != passagem.viagem.partida.tzinfo:
            raise ValueError("O horário atual e a partida devem usar o mesmo fuso horário.")
        if passagem.viagem.partida - instante < timedelta(hours=12):
            raise ValueError("Remarcações exigem pelo menos 12 horas antes da partida.")

        assentos = {a.identificacao.casefold(): a for a in nova_viagem.assentos_disponiveis(nova_classe)}
        novo_assento = assentos.get(identificacao_assento.strip().casefold())
        if novo_assento is None:
            raise ValueError("Assento indisponível ou inexistente para essa classe.")

        novo_valor = nova_viagem.tarifa(nova_classe)
        diferenca = novo_valor - passagem.valor
        if diferenca > 0 and not pagamento_aprovado:
            raise ValueError("Pagamento da diferença recusado; a passagem original permanece válida.")

        # Só altera as reservas depois de validar a nova oferta e aprovar eventual cobrança.
        novo_assento.reservar()
        passagem.assento.liberar()
        passagem.estado = EstadoPassagem.REMARCADA
        nova_passagem = Passagem(
            passagem.cliente,
            nova_viagem,
            novo_assento,
            Pagamento(novo_valor, ResultadoPagamento.APROVADO),
        )
        nova_passagem.ajuste_remarcacao = AjusteRemarcacao(
            diferenca,
            ResultadoPagamento.APROVADO,
        )
        passagem.substituida_por = nova_passagem
        self._passagens.append(nova_passagem)
        return nova_passagem

    def comprar(
        self,
        atendente: Atendente,
        cliente: Cliente,
        viagem: Viagem,
        classe: ClasseViagem,
        identificacao_assento: str,
        pagamento_aprovado: bool = True,
    ) -> Passagem:
        if not isinstance(atendente, Atendente):
            raise PermissionError("Somente o perfil de Atendente pode realizar vendas.")
        if not isinstance(cliente, Cliente):
            raise TypeError("A venda exige um cliente titular válido.")
        if not isinstance(viagem, Viagem) or not isinstance(classe, ClasseViagem):
            raise TypeError("Informe uma viagem e uma classe válidas.")
        assentos = {a.identificacao.casefold(): a for a in viagem.assentos_disponiveis(classe)}
        assento = assentos.get(identificacao_assento.strip().casefold())
        if assento is None:
            raise ValueError("Assento indisponível ou inexistente para essa classe.")

        valor = viagem.tarifa(classe)
        resultado = ResultadoPagamento.APROVADO if pagamento_aprovado else ResultadoPagamento.RECUSADO
        pagamento = Pagamento(valor, resultado)
        if resultado is ResultadoPagamento.RECUSADO:
            raise ValueError("Pagamento recusado; a passagem não foi emitida.")

        assento.reservar()
        passagem = Passagem(cliente, viagem, assento, pagamento)
        self._passagens.append(passagem)
        return passagem
