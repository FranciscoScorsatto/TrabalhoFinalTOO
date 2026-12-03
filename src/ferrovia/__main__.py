# Interface de terminal para demonstrar o fluxo de atendimento.

from datetime import date, datetime
from decimal import Decimal

from . import Assento, Atendente, CadastroViagens, Cliente, ClasseViagem, OperadorTrafego, VendaPassagens, Viagem


ARQUIVO_VIAGENS = "src/ferrovia/dados/viagens.json"


def ler_data() -> date:
    return date.fromisoformat(input("Data (AAAA-MM-DD): ").strip())


def exibir_viagens(viagens: tuple[Viagem, ...]) -> None:
    for indice, viagem in enumerate(viagens, start=1):
        ofertas = []
        for classe in viagem.classes_disponiveis:
            assentos = ", ".join(a.identificacao for a in viagem.assentos_disponiveis(classe))
            ofertas.append(f"{classe.value}: R$ {viagem.tarifa(classe)} ({assentos})")
        print(
            f"{indice}. {viagem.origem} → {viagem.destino} | "
            f"{viagem.partida:%Y-%m-%d %H:%M} | classes: "
            f"{' ; '.join(ofertas)}"
        )


def escolher_viagem(viagens: tuple[Viagem, ...]) -> Viagem:
    exibir_viagens(viagens)
    escolha = int(input("Número da viagem: "))
    if escolha < 1 or escolha > len(viagens):
        raise ValueError("Opção de viagem inválida.")
    return viagens[escolha - 1]


def ler_classe() -> ClasseViagem:
    print("1. Econômica\n2. Executiva")
    escolha = input("Classe: ").strip()
    opcoes = {"1": ClasseViagem.ECONOMICA, "2": ClasseViagem.EXECUTIVA}
    if escolha not in opcoes:
        raise ValueError("Classe inválida.")
    return opcoes[escolha]


def ler_assentos(classe: ClasseViagem) -> list[Assento]:
    identificacoes = input(
        f"Assentos da classe {classe.value} (separados por vírgula; deixe vazio para não oferecer): "
    ).strip()
    return [
        Assento(identificacao.strip(), classe)
        for identificacao in identificacoes.split(",")
        if identificacao.strip()
    ]


def cadastrar_viagem(cadastro: CadastroViagens, operador: OperadorTrafego) -> None:
    origem = input("Origem: ")
    destino = input("Destino: ")
    partida = datetime.fromisoformat(input("Partida (AAAA-MM-DD HH:MM): ").strip())
    chegada = datetime.fromisoformat(input("Chegada (AAAA-MM-DD HH:MM): ").strip())
    distancia = float(input("Distância em km: ").strip())

    tarifas = {}
    assentos = []
    for classe in ClasseViagem:
        valor = input(f"Tarifa da classe {classe.value} (deixe vazio para não oferecer): ").strip()
        if not valor:
            continue
        tarifas[classe] = Decimal(valor.replace(",", "."))
        assentos.extend(ler_assentos(classe))

    viagem = Viagem(origem, destino, partida, chegada, distancia, tarifas, assentos)
    cadastro.cadastrar(operador, viagem)
    cadastro.salvar_json(ARQUIVO_VIAGENS)
    print("Viagem cadastrada e salva com sucesso.")


def executar() -> None:
    cadastro = CadastroViagens()
    cadastro.carregar_json(ARQUIVO_VIAGENS)
    vendas = VendaPassagens()
    atendente = Atendente("Atendente de demonstração", "AT-001", "atendimento@ferrovia.example", "51999990000")
    operador = None

    while True:
        print("\n=== Trilhos do Sul ===")
        print("1. Buscar viagens")
        print("2. Comprar passagem")
        print("3. Consultar passagens de cliente")
        print("4. Cancelar passagem")
        print("5. Remarcar passagem")
        print("6. Cadastrar viagem (Tráfego)")
        print("0. Sair")
        opcao = input("Escolha: ").strip()
        try:
            if opcao == "0":
                print("Até logo.")
                return
            if opcao == "6":
                if operador is None:
                    print("Cadastro do operador de Tráfego")
                    operador = OperadorTrafego(
                        input("Nome: "),
                        input("Documento: "),
                        input("E-mail: "),
                        input("Telefone: "),
                    )
                cadastrar_viagem(cadastro, operador)
                continue
            if opcao == "1":
                opcoes = cadastro.buscar(input("Origem: "), input("Destino: "), ler_data())
                if not opcoes:
                    print("Nenhuma viagem disponível.")
                else:
                    exibir_viagens(opcoes)
            elif opcao == "2":
                opcoes = cadastro.buscar(input("Origem: "), input("Destino: "), ler_data())
                if not opcoes:
                    print("Nenhuma viagem disponível.")
                    continue
                viagem = escolher_viagem(opcoes)
                cliente = Cliente(
                    input("Nome do cliente: "),
                    input("Documento: "),
                    input("E-mail: "),
                    input("Telefone: "),
                )
                classe = ler_classe()
                assento = input("Assento: ")
                passagem = vendas.comprar(atendente, cliente, viagem, classe, assento)
                print(f"Passagem emitida: R$ {passagem.valor} — assento {passagem.assento.identificacao}.")
            elif opcao in {"3", "4", "5"}:
                documento = input("Documento do cliente: ").strip()
                passagens = tuple(p for p in vendas.passagens if p.cliente.documento == documento)
                if not passagens:
                    print("Nenhuma passagem encontrada para esse documento.")
                    continue
                for indice, passagem in enumerate(passagens, start=1):
                    print(
                        f"{indice}. {passagem.viagem.origem} → {passagem.viagem.destino} | "
                        f"{passagem.viagem.partida:%Y-%m-%d %H:%M} | "
                        f"{passagem.classe.value} | {passagem.assento.identificacao} | "
                        f"{passagem.estado.value} | R$ {passagem.valor}"
                    )
                if opcao == "3":
                    continue
                selecionada = int(input("Número da passagem: "))
                if selecionada < 1 or selecionada > len(passagens):
                    raise ValueError("Opção de passagem inválida.")
                passagem = passagens[selecionada - 1]
                if opcao == "4":
                    reembolso = vendas.cancelar(passagem, atendente)
                    print(f"Cancelada. Reembolso simulado: R$ {reembolso.valor}.")
                else:
                    opcoes = tuple(v for v in cadastro.viagens if v is not passagem.viagem and v.classes_disponiveis)
                    if not opcoes:
                        print("Não há outra viagem cadastrada com disponibilidade.")
                        continue
                    viagem = escolher_viagem(opcoes)
                    classe = ler_classe()
                    assento = input("Novo assento: ")
                    nova_passagem = vendas.remarcar(atendente, passagem, viagem, classe, assento)
                    ajuste = nova_passagem.ajuste_remarcacao
                    print(
                        f"Remarcada: R$ {nova_passagem.valor}. "
                        f"Ajuste: {ajuste.operacao} de R$ {abs(ajuste.diferenca)}."
                    )
            else:
                print("Escolha uma opção do menu.")
        except (ValueError, PermissionError) as erro:
            print(f"Não foi possível concluir a operação: {erro}")


if __name__ == "__main__":
    executar()
