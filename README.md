# Trilhos do Sul — sistema de passagens ferroviárias

> **Nome provisório.** Projeto acadêmico para a disciplina de Tecnologia Orientada a Objetos (TOO).

## Tema e objetivo

O projeto propõe um sistema de terminal em Python para venda e atendimento de passagens em uma rede ferroviária fictícia que conecta cidades do Rio Grande do Sul a Chapecó, em Santa Catarina. O atendente pesquisa viagens, registra passageiros e compras, consulta passagens e realiza cancelamentos ou remarcações conforme as regras do sistema.

O objetivo acadêmico é praticar os quatro pilares da Programação Orientada a Objetos — abstração, encapsulamento, herança e polimorfismo — e aplicar os padrões State e Strategy em um sistema com regras de negócio demonstráveis.

## Rede ferroviária proposta

As cidades abaixo formam os cinco eixos iniciais. Os nomes e as distâncias serão usados como dados de demonstração da ferrovia fictícia.

| Eixo | Traçado proposto |
| --- | --- |
| Norte de Integração | Chapecó → Passo Fundo → Erechim → Marcelino Ramos |
| Central | Passo Fundo → Cruz Alta → Santa Maria → Porto Alegre |
| Serra | Porto Alegre → Bento Gonçalves → Caxias do Sul |
| Sul Portuário | Santa Maria → Pelotas → Rio Grande |
| Mercosul e Fronteira | Santa Maria → Cacequi → Bagé, com ramal de Cacequi → Uruguaiana |

A busca poderá oferecer viagens diretas entre quaisquer duas cidades do mesmo eixo. Cada viagem oferecida terá origem e destino definidos, horários próprios e disponibilidade de assentos. O setor de Tráfego cadastra as viagens disponíveis, com origem, destino, horários, classes e assentos. Dados de demonstração poderão ser carregados para facilitar a apresentação, mas o cadastro pelo setor fará parte do sistema.

## Usuários e funcionalidades

O sistema terá três perfis de usuário:

- **Cliente:** consulta suas passagens e pode cancelar uma passagem vinculada à sua própria identificação, respeitando o prazo de cancelamento.
- **Atendente:** pesquisa viagens e realiza vendas, consultas e remarcações; também pode atender solicitações de cancelamento.
- **Setor de Tráfego:** cadastra as viagens e seus dados operacionais, incluindo origem, destino, horários, classes, assentos e disponibilidade.

Na venda, o atendente registra os dados do cliente — nome, documento, e-mail e telefone — e vincula a passagem à identificação do titular. Na primeira versão, o cliente é também o passageiro da compra. A passagem e o envio para os contatos informados são fictícios; o sistema não fará integração real com e-mail, SMS ou serviços de pagamento.

Funcionalidades planejadas:

- Pesquisar viagens por origem, destino e data, exibindo horários, classes, preços e assentos disponíveis.
- Comprar uma passagem nas classes **econômica** ou **executiva**, com pagamento simulado.
- Consultar a situação de uma passagem comprada, com acesso do cliente às próprias passagens.
- Permitir que o cliente cancele a própria passagem; o atendente também pode registrar cancelamentos solicitados no atendimento. Ambos respeitam o prazo e registram reembolso integral simulado.
- Remarcar uma passagem, escolhendo nova viagem, classe e assento, e registrando a diferença de valor como cobrança ou crédito simulado.
- Cadastrar viagens pelo perfil do setor de Tráfego, informando rota, horários, classes, assentos e disponibilidade.

## Regras de negócio iniciais

- Cada assento pode ser reservado uma única vez em cada viagem. Cancelar ou remarcar libera o assento anterior.
- O cliente só pode consultar ou cancelar passagens vinculadas à própria identificação; a permissão será verificada antes de qualquer alteração.
- O perfil de Tráfego pode cadastrar dados de viagem, mas não executa operações de venda, pagamento ou cancelamento de passagens.
- O preço usa uma distância didática do percurso e uma taxa por quilômetro; a classe aplica sua própria regra de tarifa. Os valores serão configuráveis e identificados como dados fictícios.
- Pagamentos são simulados e podem ser demonstrados como aprovados ou recusados. A passagem só é emitida após a aprovação simulada.
- Cancelamento e remarcação são permitidos quando faltarem **pelo menos 12 horas** para o embarque da viagem atual. Passado esse limite, a operação não pode ser concluída.
- O cancelamento permitido registra reembolso integral fictício. Na remarcação, o sistema compara os valores e registra a diferença como pagamento adicional ou crédito fictício.
- Uma remarcação encerra a passagem anterior com o estado “remarcada” e emite uma nova passagem para a viagem escolhida.

## Classes e aplicação de POO

A estrutura abaixo é uma proposta inicial e será detalhada durante a implementação:

| Classe ou grupo | Responsabilidade prevista |
| --- | --- |
| `Pessoa` | Abstração dos dados comuns às pessoas que participam da operação. |
| `Cliente` | Representa o titular das passagens e pode consultar ou cancelar as próprias compras. |
| `Atendente` | Realiza vendas, consultas, remarcações e atendimento de cancelamentos. |
| `OperadorTrafego` | Cadastra viagens e informa rota, horários, classes e assentos disponíveis. |
| `Corredor` | Organiza cidades e conexões de um dos eixos ferroviários. |
| `Viagem` | Representa uma oferta com origem, destino, horários, classes e assentos disponíveis. |
| `Assento` | Representa o lugar e sua disponibilidade em uma viagem. |
| `CadastroViagens` | Mantém as viagens cadastradas e restringe o cadastro ao perfil de Tráfego. |
| `Passagem` | Registra cliente titular, viagem, assento, classe, valor e estado atual. |
| `Pagamento` | Registra o resultado de uma operação de pagamento ou reembolso simulado. |
| `EstrategiaTarifa` e implementações | Calculam o preço conforme a distância e a classe escolhida. |
| Estados de passagem | Controlam operações disponíveis para passagens emitidas, canceladas ou remarcadas. |

Os pilares serão demonstrados desta forma:

- **Abstração:** representar conceitos do domínio por classes e contratos, como pessoa, perfil de usuário, viagem e estratégia de tarifa.
- **Encapsulamento:** proteger dados e disponibilidade; alterações ocorrerão por operações do domínio, como reservar, liberar, cancelar e remarcar.
- **Herança:** `Cliente`, `Atendente` e `OperadorTrafego` especializam a abstração `Pessoa`.
- **Polimorfismo:** estratégias de tarifa oferecem a mesma operação de cálculo com resultados diferentes para cada classe.

## Padrões de projeto

- **State:** cada estado da passagem controla as operações permitidas. Uma passagem emitida pode ser cancelada ou remarcada dentro do prazo; uma passagem encerrada não aceita novas operações incompatíveis.
- **Strategy:** as classes econômica e executiva calculam tarifas por meio de estratégias intercambiáveis, mantendo o fluxo de compra independente da regra específica de preço.

State atende à exigência de incluir Factory e/ou State. Strategy será o padrão adicional pesquisado e aplicado.

## Roteiro de desenvolvimento

1. **Preparação do repositório:** confirmar com a turma que o tema não se repete, criar a estrutura Python e registrar a ideia inicial.
2. **Domínio e perfis:** modelar pessoas, clientes, atendentes, operadores de Tráfego, corredores, viagens, classes e assentos.
3. **Cadastro de viagens:** permitir ao perfil de Tráfego cadastrar viagens, horários, classes e assentos; preparar também dados fictícios para demonstração. (Implementado inicialmente.)
4. **Busca de viagens:** implementar pesquisa por origem, destino e data, com disponibilidade por classe e assento. (Busca direta implementada.)
5. **Compra:** registrar o cliente titular, escolher classe e assento, simular pagamento e emitir a passagem vinculada a ele.
6. **Consulta, permissões e State:** consultar passagens conforme o perfil e implementar cancelamento e reembolso simulado, incluindo validação de titularidade e o limite de 12 horas.
7. **Tarifas e Strategy:** calcular valores por distância e classe; aplicar o cálculo à compra e à remarcação.
8. **Remarcação e terminal:** permitir ao atendente escolher nova viagem, classe e assento, liberar o assento anterior, registrar a diferença de valor e organizar os menus.
9. **Documentação e apresentação:** completar instruções, demonstração, cenários de teste e histórico de commits.

Cada etapa será discutida e implementada passo a passo antes do commit correspondente. A interface gráfica e integrações reais de pagamento e envio de mensagens ficam fora da primeira versão.

## Testes e demonstração planejados
1
Os cenários abaixo serão implementados em scripts de teste ou demonstrações práticas, conforme a estrutura final do projeto:

- Encontrar uma viagem direta entre duas cidades do mesmo eixo e não oferecer uma combinação de eixos como se fosse uma única viagem direta.
- Permitir que o perfil de Tráfego cadastre uma viagem com horários, classes e assentos; impedir que esse perfil realize venda ou cancelamento.
- Impedir a reserva duplicada do mesmo assento na mesma viagem e disponibilizá-lo novamente após cancelamento ou remarcação.
- Comparar o cálculo de tarifa econômica e executiva para o mesmo percurso.
- Demonstrar compra com pagamento aprovado e recusa simulada sem emissão de passagem.
- Permitir cancelamento e remarcação no limite de 12 horas e bloquear essas operações depois do limite.
- Permitir ao cliente cancelar uma passagem própria e impedir que consulte ou cancele uma passagem vinculada a outro titular.
- Conferir reembolso integral no cancelamento e cobrança adicional ou crédito simulado na remarcação.
- Confirmar que uma passagem cancelada ou substituída não aceita operações incompatíveis com seu estado.

O enunciado também pede instruções de execução e testes no README. Essas instruções serão completadas quando os comandos e scripts existirem; não há código implementado nesta etapa.

## Detalhamento de Aprendizado

Esta seção será atualizada durante e após o desenvolvimento, com a experiência real do aluno.

- **Dificuldades encontradas:** preencher ao longo do projeto, incluindo desafios na implementação de State, Strategy e nas regras de remarcação.
- **Como resolvi:** registrar as decisões, consultas e experimentos que ajudaram a superar cada dificuldade.
- **Principal aprendizado:** resumir o que foi aprendido sobre POO, padrões e construção incremental do sistema.

## Declaração de Uso de IA

- **Ferramenta e modelo:** ChatGPT/Codex, modelo GPT-6 indicado pelo ambiente de trabalho.
- **Uso neste estágio:** apoio para interpretar os requisitos do enunciado, organizar as regras de negócio e estruturar esta proposta de README e roteiro.
- **Aprendizado com o uso:** a ferramenta ajudou a transformar a ideia em regras e etapas verificáveis. Aprendizado na arquitetura e organização do projeto, no estudo de diferentes padrões de projetos e qual o melhor para essa aplicação.

## Execução e testes

O sistema está em implementação. Já existem os modelos de pessoas, o cadastro de viagens e a busca direta por origem, destino e data. A busca ignora diferenças entre maiúsculas e minúsculas, lista primeiro as partidas mais cedo e não retorna viagens sem assentos livres. O cadastro aceita origem, destino, horários, distância, tarifas por classe e assentos. Os dados de demonstração ficam em `src/ferrovia/dados/viagens.json`; `criar_viagem_demo()` carrega a primeira viagem desse arquivo.

Para usar a estrutura atual, abra o Python com `PYTHONPATH=src python` na raiz do repositório e execute:

```python
from datetime import date
from ferrovia import CadastroViagens

cadastro = CadastroViagens()
cadastro.carregar_json("src/ferrovia/dados/viagens.json")
print(cadastro.viagens)
opcoes = cadastro.buscar("Passo Fundo", "Santa Maria", date(2027, 3, 15))
for viagem in opcoes:
    print(viagem.partida, viagem.chegada, viagem.classes_disponiveis)

# Depois de cadastrar ou alterar viagens, salve-as novamente:
cadastro.salvar_json("src/ferrovia/dados/viagens.json")
```

As instruções completas de instalação, execução e os cenários de demonstração serão atualizados nas próximas etapas.
