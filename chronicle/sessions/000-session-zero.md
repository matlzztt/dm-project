---
id: session.000
kind: session
number: 0
title: Session zero
date_played: null
status: stub
present: []
entities:
  - place.the-foundry
  - place.nightclub
  - person.matt-hoffer
---

# Sessão 0 — a primeira noite

> **Isto é um esboço, não o registro.** Matheus deve um relatório completo da
> sessão 0; escrito em 2026-08-13 a partir do que ele contou de passagem, para
> que os fatos que **mudam entidades** não se percam enquanto o relatório não
> vem. Quando ele chegar, este arquivo é substituído.

**Um registro de sessão refere; nunca re-descreve.** Se a sessão mudou alguém, a
mudança vai no arquivo da pessoa e aqui fica a linha dizendo que mudou. Regra
em [`../../docs/chronicle-model.md`](../../docs/chronicle-model.md) §6.

## O que aconteceu

- Os personagens **acordaram no piso de vazamento da Fundição**, ao anoitecer,
  sem sire e sem explicação — a abertura sugerida em
  [`../narration/opening.md`](../narration/opening.md).
- **A maioria se alimentou de ratos.** Animal Blood sacia normalmente em BP 0–1
  e não potencializa Discipline nenhuma, que é a primeira lição desenhada para
  aquele lugar.
- Saíram para a rua e **foram abordados por assaltantes, consumidos num beco.**
- **Todos saciados menos um, que se recusou a matar.**
- Perambularam até **a boate**, do outro lado do corte.
- Na boate, a personagem **Malkaviana teve a primeira visão** e sentiu as
  presenças Kindred do bairro. Tratamento, mecânica e o texto da visão em
  [`../hooks/the-blood-trade.md`](../hooks/the-blood-trade.md) §1.

## O que isso mudou no distrito

*Estes são os fatos que precisam viver nas entidades, e é por isso que este
esboço existe agora em vez de esperar o relatório.*

| Fato | Consequência | Onde já está registrado |
|---|---|---|
| Corpos secos num beco | O fio 1 deixou de ser hipótese. **O Duchesne vem** — ele é a segunda pessoa a notar um padrão | [`../hooks/three-threads.md`](../hooks/three-threads.md) |
| O Rick dorme na porta do estúdio, que fecha às quatro | Provavelmente **viu**. Vinte anos gritando sem prova, e acabou de ver | [`../people/person.rick-aycoke.md`](../people/person.rick-aycoke.md) |
| Um personagem não se alimentou | Hunger alta, e a resposta impressa é a Ocupação — o prédio do porão | [`../places/place.the-squat.md`](../places/place.the-squat.md) |
| A Malkaviana sentiu **três** | E não sentiu o agiota. Quando a mesa perceber, é a informação mais assustadora da crônica | [`../people/person.the-shark.md`](../people/person.the-shark.md) |

## Em aberto, e trava um registro de entidade

**Um dos assaltantes era o Matt Hoffer?** A fila do fechamento do estúdio é de
uma pessoa só *"porque duas acabariam com ela"*, e este mês é dele. Se era,
`person.matt-hoffer.md` muda de `status: alive` para `status: dead`, os elos 1
e 2 quebram, e o Jie Lin procura substituto em uma semana.

Está marcado como `undecided:` no frontmatter dele, e é a única entidade da
crônica cujo estado depende de uma pergunta sobre uma cena já jogada.

## O que falta neste arquivo

Nomes dos personagens, clãs, predator types, quem se recusou a matar, o que
cada um fez na boate, e a fala da visão como foi narrada de verdade. Tudo isso
é o relatório que Matheus deve — e **os personagens jogadores ainda não existem
como entidades em `people/`**, o que é a maior lacuna da crônica agora que a
estrutura suporta um arquivo por pessoa.
