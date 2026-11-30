# Roteiro da apresentação (opcional no roteiro da disciplina)

Cerca de 8 minutos. Antes de começar: `.venv\Scripts\python -m streamlit run app/simulador.py`.

## 1. O problema (1 min)

Qual preço cobrar em cada região e horário. Barato demais gera fila; caro demais afasta passageiros. Dados reais: corridas do Uber em Nova York, agosto de 2026 (TLC).

## 2. O modelo (1 min)

Variável: o multiplicador de preço por zona e hora, entre 0,8 e 3. Objetivo: receita menos penalidade pela fila acima do limite. Restrições: oferta, demanda que cai quando o preço sobe, fila máxima e suavização entre horas. Com corridas inteiras, o problema é inteiro não linear.

## 3. Simulador (2 min)

Aba "Simulador": escolher LaGuardia, 18 h. Mostrar os dois preços lado a lado. Triplicar a demanda e mostrar o preço subir. Clicar em "Restaurar previsão".

## 4. Machine Learning e impacto (2 min)

Aba "Resultados", partes 1 e 2.

- A floresta aleatória erra menos que a referência: MAE 10,47 contra 12,52.
- Otimizar ganha 17% no objetivo e 4,7% na receita sobre não otimizar (simulado no modelo).
- **Ponto de discussão:** na semana, o ML não decidiu melhor que a previsão simples.

## 5. Exato contra algoritmo genético (2 min)

Parte 3.

- Ipopt: 0,08 s. Algoritmo genético: 27,5 s.
- Diferença de 0,097% (limite aceito: 1%).
- Intensificar funcionou melhor que explorar.

## Perguntas prováveis

| Pergunta | Resposta |
|---|---|
| Os ganhos são reais? | Não. São simulados: a reação ao preço (elasticidade 1,5) foi assumida, não medida. |
| Por que o preço quase sempre cai? | A oferta de referência é o percentil 90 das corridas da zona, acima da demanda da maioria das horas. |
| Por que o ML não decidiu melhor? | Não foi testado. Hipótese: ele subestima um pouco mais, e o modelo pune mais quem subestima. |
| O Ipopt acha o ótimo global? | No caso contínuo deste dia, sim: ele alcança o teto calculado por fórmula. |
| Para que serve a metaheurística aqui? | Chega perto sem exigir que o modelo seja escrito para um solver, ao custo de tempo e de ajuste de parâmetros. |
| O que é explorar e intensificar? | Explorar é espalhar a busca; intensificar é refinar em volta das melhores soluções. |
