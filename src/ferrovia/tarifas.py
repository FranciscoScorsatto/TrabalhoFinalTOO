# Estratégias de cálculo de tarifa por quilômetro e classe.

from abc import ABC, abstractmethod
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path


class EstrategiaTarifa(ABC):
    @abstractmethod
    def calcular(self, distancia_km: float) -> Decimal:
        raise NotImplementedError("A estratégia deve calcular a tarifa.")


class TarifaEconomica(EstrategiaTarifa):
    def __init__(self, valor_por_km: Decimal) -> None:
        self.valor_por_km = valor_por_km

    def calcular(self, distancia_km: float) -> Decimal:
        return (Decimal(str(distancia_km)) * self.valor_por_km).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class TarifaExecutiva(EstrategiaTarifa):
    def __init__(self, valor_por_km: Decimal) -> None:
        self.valor_por_km = valor_por_km

    def calcular(self, distancia_km: float) -> Decimal:
        return (Decimal(str(distancia_km)) * self.valor_por_km).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def carregar_estrategias() -> dict[str, EstrategiaTarifa]:
    caminho = Path(__file__).parent / "dados" / "tarifas.json"
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    try:
        economica = Decimal(str(dados["econômica"]))
        executiva = Decimal(str(dados["executiva"]))
    except (KeyError, ValueError) as erro:
        raise ValueError("Configuração de tarifas inválida.") from erro
    if not economica.is_finite() or economica <= 0 or not executiva.is_finite() or executiva <= 0:
        raise ValueError("As tarifas por quilômetro devem ser positivas e finitas.")
    return {
        "econômica": TarifaEconomica(economica),
        "executiva": TarifaExecutiva(executiva),
    }


ESTRATEGIAS_TARIFA = carregar_estrategias()
