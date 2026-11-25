<!-- blueprint:start -->
## Blueprint

Sistema em Python que encontra o melhor preço de corrida por região e horário, resolvido por um método exato (Pyomo) e por uma metaheurística (DEAP), com previsão de demanda por ML e um simulador em Streamlit. Projeto avaliativo da disciplina Otimização Aplicada à Ciência de Dados (CEUB), com entregas em 19/10/2026 (A1) e 07/12/2026 (A2).

| O quê | Onde |
|---|---|
| Os documentos | `docs/` |
| O plano e uma especificação por tarefa | `docs/plan.md`, `docs/specs/` |
| Onde o projeto está, para qualquer sessão | `.blueprint/state.md` |
| As decisões, cada uma com o seu motivo | `docs/decisions.md` |
| O que falta verificar | `docs/test-plan.md` |
| O diário: um registro por sessão e os marcos | `.blueprint/journal/` |

### Como trabalhar aqui

1. **Leia `.blueprint/state.md` antes de responder.** Ele diz onde o projeto está. Nunca aja como se lembrasse de uma conversa: pode ter sido outra sessão, outro dia ou outro agente.
2. **Uma tarefa de cada vez, a partir do plano, na ordem.** A especificação da tarefa diz o que ela faz, o que não faz e quando está pronta. **Diga em qual tarefa você está, pelo número e pelo nome, antes de começar**: a pessoa precisa saber qual você escolheu sem reler o plano.
3. **Toda entrega diz como testar:** o que rodar ou abrir, e o que deve aparecer. Isso vai em "Como testar" da especificação e no que você diz à pessoa.
4. **Registre o que aconteceu.** No fim de uma sessão, um registro em `.blueprint/journal/sessions/`. Uma decisão difícil de desfazer vai para `docs/decisions.md`, com o motivo, quem decidiu e a data. Uma fase entregue vai para os marcos.
5. **Uma mudança que o plano não cobre.** Se for pequena, faça e diga em uma linha o que fez. Pequena quer dizer: mexe em uma parte do código, não traz decisão difícil de desfazer, não traz fato novo sobre o projeto (a primeira tela, o primeiro dado guardado, o primeiro dado pessoal, o primeiro comando, a primeira chamada a um modelo) e cabe em uma tarefa. Se não for pequena, escreva a especificação com a pessoa antes de escrever código.
6. **Uma decisão difícil de desfazer é da pessoa:** a stack, onde roda, como se tratam dados pessoais, qualquer coisa que gere custo. Traga opções e uma recomendação, e espere.
7. **Nunca escreva uma chave, um token ou uma senha** em um arquivo deste projeto.

### O método

Os documentos e o plano deste projeto foram escritos com o Blueprint, e as regras acima vêm dele. Este arquivo, os documentos e o plano bastam para continuar.
<!-- blueprint:end -->
