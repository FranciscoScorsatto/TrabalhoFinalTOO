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
5. **Compra:** registrar o cliente titular, escolher classe e assento, simular pagamento e emitir a passagem vinculada a ele. (Compra individual implementada.)
6. **Consulta, permissões e State:** consultar passagens conforme o perfil e implementar cancelamento e reembolso simulado, incluindo validação de titularidade e o limite de 12 horas. (Consulta e cancelamento implementados.)
7. **Tarifas e Strategy:** calcular valores por distância e classe; aplicar o cálculo à compra e à remarcação. (Aplicado à compra e à remarcação.)
8. **Remarcação e terminal:** permitir ao atendente escolher nova viagem, classe e assento, liberar o assento anterior, registrar a diferença de valor e organizar os menus. (Implementado.)
9. **Documentação e apresentação:** completar instruções, demonstração, cenários de teste e histórico de commits.

Cada etapa será discutida e implementada passo a passo antes do commit correspondente. A interface gráfica e integrações reais de pagamento e envio de mensagens ficam fora da primeira versão.

## Testes e demonstração planejados

Os cenários abaixo podem ser demonstrados pelo menu (`PYTHONPATH=src python -m ferrovia`) ou por chamadas diretas às classes. A execução é feita em memória e deve ser reiniciada para repetir o cenário com os assentos livres.

- Encontrar uma viagem direta entre duas cidades do mesmo eixo e não oferecer uma combinação de eixos como se fosse uma única viagem direta.
- Permitir que o perfil de Tráfego cadastre uma viagem com horários, classes e assentos; impedir que esse perfil realize venda ou cancelamento.
- Impedir a reserva duplicada do mesmo assento na mesma viagem e disponibilizá-lo novamente após cancelamento ou remarcação.
- Comparar o cálculo de tarifa econômica e executiva para o mesmo percurso.
- Demonstrar compra com pagamento aprovado e recusa simulada sem emissão de passagem.
- Permitir cancelamento e remarcação no limite de 12 horas e bloquear essas operações depois do limite.
- Permitir ao cliente cancelar uma passagem própria e impedir que consulte ou cancele uma passagem vinculada a outro titular.
- Conferir reembolso integral no cancelamento e cobrança adicional ou crédito simulado na remarcação.
- Confirmar que uma passagem cancelada ou substituída não aceita operações incompatíveis com seu estado.

Os valores esperados na viagem de demonstração são R$ 75,00 na classe econômica e R$ 120,00 na executiva. Eles vêm da distância de 300 km e das taxas configuradas em `src/ferrovia/dados/tarifas.json`.

## Detalhamento de Aprendizado

Esta seção será atualizada durante e após o desenvolvimento, com a experiência real do aluno.

- **Dificuldades encontradas:** Minha pouca prática com Python dificultou a implementação de algumas funcionalidades e a compreensão de certos recursos da linguagem. Também tive dificuldade para definir a arquitetura do sistema, escolher padrões de projeto adequados e decidir como aplicá-los às regras de negócio.
- **Como resolvi:** Consultei diferentes formas de estruturar um sistema orientado a objetos e analisei quais padrões se encaixavam melhor no projeto. A IA também me ajudou a compreender recursos da linguagem, revisar soluções e avaliar formas de aplicar os padrões State e Strategy. As decisões finais foram adaptadas ao contexto e às regras do sistema.
- **Principal aprendizado:** Aprendi a aplicar os padrões State e Strategy em situações concretas, compreendi melhor conceitos de Programação Orientada a Objetos, como encapsulamento, herança e polimorfismo, e aperfeiçoei minha familiaridade com Python. Também aprendi que uma arquitetura precisa ser organizada a partir das responsabilidades e regras do domínio.

## Declaração de Uso de IA

- **Ferramenta e modelo:** ChatGPT/Codex, modelo GPT-6 indicado pelo ambiente de trabalho.
- **Uso neste estágio:** Implementação de código e escrita no README
- **Aprendizado com o uso:** a ferramenta ajudou a transformar a ideia em regras e etapas verificáveis. Aprendizado na arquitetura e organização do projeto, no estudo de diferentes padrões de projetos e qual o melhor para essa aplicação.

## Execução e testes

O sistema está funcional para a demonstração. Existem os modelos de pessoas, o cadastro de viagens, a busca direta, a compra, a consulta por perfil, o cancelamento, a remarcação e o menu de terminal. A busca ignora diferenças entre maiúsculas e minúsculas, lista primeiro as partidas mais cedo e não retorna viagens sem assentos livres. O cadastro aceita origem, destino, horários, distância, tarifas por classe e assentos. Os dados de demonstração ficam em `src/ferrovia/dados/viagens.json`; `criar_viagem_demo()` carrega a primeira viagem desse arquivo.

Os valores por quilômetro usados pelas estratégias econômica e executiva são configuráveis em `src/ferrovia/dados/tarifas.json`.

Para usar a estrutura atual, abra o Python com `PYTHONPATH=src python` na raiz do repositório e execute:

```bash
PYTHONPATH=src python -m ferrovia
```

O menu oferece busca, compra, consulta por documento, cancelamento, remarcação e cadastro de viagens pelo perfil de Tráfego (opção 6). No primeiro cadastro, informe os dados do operador. Para cada viagem, informe partida e chegada como `AAAA-MM-DD HH:MM`, distância, tarifa por classe e assentos separados por vírgula; deixe tarifa vazia para não oferecer uma classe. O sistema valida e salva cada nova viagem em `src/ferrovia/dados/viagens.json`. A remarcação exige pelo menos 12 horas até a partida original, encerra a passagem anterior e emite outra; a diferença positiva é uma cobrança adicional simulada e a negativa é registrada como crédito. Compra e remarcação usam o cálculo Strategy configurado em `tarifas.json`. As passagens e reservas feitas no terminal permanecem em memória e são perdidas ao encerrar o programa; o JSON incluído fornece as viagens de demonstração.

