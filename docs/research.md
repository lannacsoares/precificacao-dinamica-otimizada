# Pesquisa

**Projeto:** precificacao-dinamica · **Versão:** 0.1 · **Data:** 2026-10-14

> **Em resumo:** foram pesquisadas três perguntas.
> 1. Base de dados: o conjunto de alto volume de aluguel de veículos com motorista (HVFHV) dos registros públicos da TLC de Nova York, filtrado para o Uber. Traz zona, horário e tarifa por corrida, em arquivos mensais gratuitos. Não traz oferta de motoristas nem multiplicador de preço, que serão aproximados.
> 2. Stack e onde roda: Pyomo para o modelo exato (cobre as três classes de solver do roteiro), algoritmo genético com DEAP, simulador em Streamlit, tudo rodando no computador da autora. O Google Colab gratuito restringe aplicativos web e tem memória padrão.
> 3. Objetivo do preço mais fiel ao Uber: maximizar a receita da plataforma sujeita à saúde do mercado (demanda atendida limitada pela oferta e espera máxima). O Uber não publica a fórmula; o que é público é o princípio.

## Qual base de dados reais de corridas de aplicativo usar na formulação, nos solvers e no modelo de ML?

- **Decisão:** recomendada: o conjunto HVFHV dos registros públicos da TLC (`fhvhv_tripdata`), filtrando as corridas do Uber (`hvfhs_license_num` = HV0003). A escolha está em aberto até a pessoa confirmar.
- **Motivo:** é o único conjunto público que reúne, por corrida de aplicativo, região, horário e tarifa, sem custo e em arquivos mensais já prontos. Isso atende o critério de dados reais já registrados, sem tempo real, e dá para começar a A1 sem coletar nada.
- **O que a base traz** (dicionário oficial, 25 campos):
  - zona de embarque e de desembarque (`PULocationID`, `DOLocationID`, de 1 a 263);
  - horário do pedido, da chegada ao ponto e do embarque (`request_datetime`, `on_scene_datetime`, `pickup_datetime`) e do fim da corrida (`dropoff_datetime`);
  - distância e duração (`trip_miles`, `trip_time`);
  - tarifa antes de taxas e gorjeta (`base_passenger_fare`), mais pedágio, taxas, gorjeta e a taxa de congestionamento (`cbd_congestion_fee`, desde 05/01/2025);
  - pagamento do motorista (`driver_pay`);
  - indicadores de corrida compartilhada e de veículo acessível;
  - empresa: HV0002 Juno, HV0003 Uber, HV0004 Via, HV0005 Lyft.
- **Formato e download:** arquivos Parquet mensais, no padrão `https://d37ci6vzurychx.cloudfront.net/trip-data/fhvhv_tripdata_AAAA-MM.parquet`. O mais recente listado na página é agosto de 2026, e a TLC diz publicar com cerca de dois meses de atraso. A tabela de zonas (CSV) e o mapa (shapefile) estão na mesma página e no guia da TLC.
- **O que a base não traz, e como o projeto contorna:**
  - *Multiplicador de preço (surge):* não existe como campo. Dá para calcular o preço por milha e por minuto a partir de `base_passenger_fare`, `trip_miles` e `trip_time`.
  - *Oferta de motoristas:* não há identificação de motorista. A oferta será aproximada pela capacidade de atendimento da zona, um percentil alto das corridas por hora na zona, e o tempo de espera pela diferença entre `pickup_datetime` e `request_datetime`. A demanda de referência é o número de corridas observadas na zona e na hora.
  - *Demanda não atendida:* a base só tem corridas que aconteceram. A demanda observada é, portanto, a demanda atendida.
- **Alternativas:**
  - *Registros de táxi amarelo e verde:* têm tarifa, mas o táxi segue tabela fixa, então não representa preço dinâmico. Ficou de fora.
  - *FHV (baixo volume):* não traz tarifa. Ficou de fora.
  - *Contagem mensal de embarques por zona e setor (NYC Open Data):* muito agregada, sem horário nem preço. Pode servir só como conferência de volume.
- **Fontes:**
  - Página oficial da TLC, "TLC Trip Record Data", lida em 2026-10-14: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
  - Dicionário de dados oficial do HVFHV, lido em 2026-10-14: https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_hvfhs.pdf
  - Guia oficial dos registros de corridas, lido em 2026-10-14: https://www.nyc.gov/assets/tlc/downloads/pdf/trip_record_user_guide.pdf
  - Catálogo data.gov da contagem de embarques por zona (espelho do NYC Open Data, não é a página oficial), lido em 2026-10-14: https://catalog-beta.data.gov/dataset/pickups-and-drop-offs-by-taxi-zone-and-industry

## Qual stack usar (modelagem exata, metaheurística, simulador) e onde rodar?

Critérios usados: os declarados no estado do projeto (Python; ferramentas do roteiro com CBC para linear, Ipopt para não linear contínuo e Couenne para inteiro não linear; dados já registrados; notebook com relatório mais simulador; individual; A1 em cinco dias). Limite de custo ou de máquina não foi dito.

- **Decisão:** a pessoa aceitou todas as recomendações (D-001 a D-003):
  - modelagem exata: **Pyomo**;
  - metaheurística: **algoritmo genético com DEAP**;
  - simulador: **Streamlit**;
  - onde roda: **no computador da autora**, com Python 3.10 ou mais novo.
- **Motivo:**
  - *Pyomo:* o roteiro pede CBC, Ipopt e Couenne, e o Pyomo modela as três classes (linear, não linear contínuo e inteiro não linear). O PuLP é um modelador de programação linear e inteira, então não cobre Ipopt nem Couenne.
  - *DEAP:* biblioteca pronta de algoritmos evolutivos, com operadores de cruzamento, mutação e seleção. Não foram pesquisadas bibliotecas de Simulated Annealing; escolher o algoritmo genético com DEAP evita essa busca com a A1 em cinco dias.
  - *Streamlit:* transforma um script Python em aplicativo interativo, roda no computador com um comando e pode ser publicado de graça. O simulador é de uma tela só.
  - *No computador:* os arquivos mensais de corridas são grandes e o Colab gratuito tem memória padrão, limite de 12 horas e restrição a hospedar aplicativos web, o que atrapalha o simulador.
- **Versões lidas hoje:**
  - Pyomo 6.9.5: Python de 3.9 a 3.14, licença BSD, `pip install pyomo`.
  - PuLP 3.3.2, de 25/05/2026: Python 3.10 ou mais novo, MIT. O CBC não vem mais junto; instala-se com `pip install pulp[cbc]`.
  - DEAP 1.4.4, de 17/04/2026: licença LGPL, `pip install deap`.
  - Streamlit 1.65.0, de 02/10/2026: Python 3.10 ou mais novo, Apache-2.0, `pip install streamlit`.
- **Como instalar os solvers:** o comando `idaes get-extensions` baixa os binários de Ipopt, CBC e Couenne para Windows, macOS e Linux. Os binários do macOS com processador Intel não trazem as bibliotecas HSL. Também é preciso citar o HSL em trabalhos publicados que o usem.
- **Alternativas:**
  - *PuLP:* mais simples para modelos lineares, mas só cobre o CBC do roteiro. Ficou de fora porque o roteiro exige Ipopt e Couenne.
  - *Simulated Annealing:* aceito pelo roteiro; as bibliotecas disponíveis não foram pesquisadas. Pode entrar como segunda metaheurística na A2, se sobrar tempo.
  - *Voilà (notebook como painel):* converte um notebook em aplicativo web; a documentação lida mostra a versão estável 0.5.8 e direitos de 2020. Ficou de fora por ser menos direto para controles e resultados lado a lado.
  - *Google Colab:* serve para rodar os notebooks sem instalar nada. Não serve para o simulador, pelas restrições do plano gratuito.
- **Fontes:**
  - Página do PuLP no GitHub, lida em 2026-10-14: https://github.com/coin-or/PuLP
  - Documentação do Pyomo sobre como resolver modelos, lida em 2026-10-14: https://pyomo.readthedocs.io/en/stable/solving_pyomo_models.html
  - Página do Pyomo no PyPI, lida em 2026-10-14: https://pypi.org/project/Pyomo/
  - Binários de solvers do IDAES (Ipopt, CBC, Couenne), lidos em 2026-10-14; não é a página do Pyomo, é um projeto de terceiros que distribui os binários: https://github.com/IDAES/idaes-pse/blob/2.2.0/docs/tutorials/getting_started/binaries.rst
  - Página do DEAP no PyPI, lida em 2026-10-14: https://pypi.org/project/deap/
  - Página do Streamlit no PyPI, lida em 2026-10-14: https://pypi.org/project/streamlit/
  - Streamlit Community Cloud, lida em 2026-10-14: https://docs.streamlit.io/deploy/streamlit-community-cloud
  - Perguntas frequentes do Google Colab, lidas em 2026-10-14: https://research.google.com/colaboratory/faq.html
  - Documentação do Voilà, lida em 2026-10-14: https://voila.readthedocs.io/en/stable/

## Qual objetivo de preço reproduz melhor o jeito que o Uber trabalha?

Critérios usados: a pessoa pediu a maior fidelidade possível ao funcionamento do Uber; o roteiro pede variáveis contínuas, inteiras e binárias e solvers de três classes.

- **O que é público sobre o Uber:**
  - A página oficial descreve o preço dinâmico como resposta a uma demanda maior que a oferta de motoristas. O objetivo declarado é garantir que quem precisa de uma corrida consiga uma. A página não explica o cálculo.
  - O preço é atualizado em tempo real e vale para áreas específicas, de modo que um bairro pode ter aumento e outro não. Pode aparecer como multiplicador sobre a tarifa padrão, como valor adicional ou dentro de um preço fechado, conforme a cidade.
  - O artigo de pesquisa publicado pelo Uber, "Surge Pricing Solves the Wild Goose Chase", descreve o risco central do mercado. Com demanda alta e poucos motoristas livres, o motorista é despachado para passageiros distantes, perde tempo e ganho, alguns saem, e a falta de motoristas piora. O preço dinâmico evita essa espiral. Na calibração do artigo, bem-estar e lucro caem muito quando o preço fica abaixo de um limite, então evitar a espiral é a principal preocupação do preço.
- **Decisão:** a pessoa aceitou a recomendação (D-004): maximizar a receita da plataforma (preço vezes corridas atendidas), sujeita a restrições de saúde do mercado:
  - corridas atendidas não passam da oferta de motoristas na região e no horário;
  - o tempo de espera não passa de um limite;
  - o preço fica entre um piso e um teto, como um multiplicador sobre a tarifa base.
- **Motivo:** reproduz o princípio que o Uber torna público, que é manter o mercado em equilíbrio para que haja carro disponível, sem esquecer que a plataforma também busca receita. Além disso encaixa nas três classes de solver do roteiro: com faixas de preço fixas, fica linear (CBC); com a demanda reagindo ao preço de forma contínua, fica não linear (Ipopt); com as duas coisas juntas (faixa escolhida por variável binária), fica inteiro não linear (Couenne).
- **Alternativas:**
  - *Só maximizar receita, sem restrições de mercado:* é a mais simples, mas ignora o que o Uber diz buscar, que é ter carro disponível, e tende a subir o preço sem limite.
  - *Só equilibrar demanda e oferta (preço que zera o desequilíbrio):* é a mais próxima do objetivo declarado, mas não tem receita nem lucro como objetivo, o que deixa o problema de otimização menos interessante para a disciplina.
- **Fontes:**
  - Página oficial do Uber, "How surge pricing works", lida em 2026-10-14: https://www.uber.com/ca/en/drive/driver-app/how-surge-works/
  - Artigo "Surge Pricing Solves the Wild Goose Chase", na página de pesquisa do Uber (resumo), lido em 2026-10-14: https://www.uber.com/blog/research/surge-pricing-solves-the-wild-goose-chase
  - Resumo do mesmo artigo hospedado pela Microsoft Research (hospedagem de terceiros), lido em 2026-10-14: https://www.microsoft.com/en-us/research/wp-content/uploads/2017/06/ECabstract.pdf
  - Lista de postagens do blog do Uber sobre preço, lida em 2026-10-14 (inclui "Driver Surge Pricing", de 2018, não lido): https://www.uber.com/en-GB/blog/search/pricing%20model/page/2

## Não verificado

- Tamanho real dos arquivos mensais e quantidade de linhas: o servidor de arquivos da TLC recusou o acesso a partir do ambiente de trabalho. Será conferido no download, feito no seu computador.
- Licença de uso: a página oficial não traz declaração de licença nem termos de uso. Ela só avisa que a TLC não garante a exatidão dos dados. Para um trabalho acadêmico, citar a fonte basta.
- Atualização: o guia diz que a TLC atualiza os dados a cada seis meses, mas a página oficial, lida hoje, fala em cerca de dois meses de atraso. Vale a página, que é mais recente.
- As colunas foram lidas no dicionário de dados e não num arquivo baixado. Serão conferidas no primeiro download.
- A página do Pyomo lida não cita Ipopt nem Couenne pelo nome. Ela diz que qualquer solver que leia arquivos `.nl` pode ser usado, e a página do IDAES diz que seus binários de Ipopt e Couenne funcionam com o Pyomo. A chamada real dos três solvers a partir do Pyomo será testada na instalação.
- Os limites do Streamlit Community Cloud (memória e número de aplicativos) não aparecem na página lida. Só importam se o simulador for publicado.
- Os números de memória e disco do plano gratuito do Colab não são informados nas perguntas frequentes.
- Não foi verificado qual sistema operacional e quanta memória tem o computador da autora, o que decide se `idaes get-extensions` serve.
- A fórmula real do preço do Uber não é pública. O que foi lido são a descrição oficial e o resumo de um artigo de pesquisa; o corpo do artigo, com o modelo de demanda, de oferta e de espera, não foi lido.
- A forma como a demanda reage ao preço (elasticidade) não foi pesquisada. A base de corridas não traz o multiplicador de preço, então a elasticidade não sai direto dos dados; será assumida e variada na análise de sensibilidade, a decidir na tarefa 1.1.
