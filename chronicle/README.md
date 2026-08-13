---
id: index.chronicle
kind: index
---

# A crônica — o Caldeirão

O distrito onde o jogo acontece: seis quarteirões de Chicago no começo dos anos
2000, dezenove pessoas, seis lugares, uma corrente de quinze elos e uma
operação em cima dela.

**Isto era `session-0/` até 2026-08-13.** O nome era uma mentira sobre o
conteúdo — nada aqui pertence a *uma sessão*; pertence à crônica. A sessão zero
é a noite em que essas coisas foram apresentadas, que é um fato *sobre* elas e
não um recipiente *para* elas. Ela agora vive em
[`sessions/000-session-zero.md`](sessions/000-session-zero.md), que é onde o
termo está certo. A justificativa completa está em
[`../docs/chronicle-model.md`](../docs/chronicle-model.md).

---

## Por onde entrar

**Depende do momento**, e é assim que esta pasta está organizada:

| Momento | Abra | O que é |
|---|---|---|
| **Claude, chegando nesta pasta** | [`CLAUDE.md`](CLAUDE.md) | Ordem de leitura, as cinco regras, as receitas para acrescentar coisas, e o que já deu errado aqui |
| **No meio da cena** | ★ [`MESA.md`](MESA.md) | Uma tela. Elenco, lugares, relógios, o que os jogadores sabem, e as regras que você mais consulta. Derivado de tudo o mais |
| **Preparando a sessão** | [`hooks/`](hooks/three-threads.md) e [`sessions/`](sessions/) | No que abrir, o que está vivo, o que aconteceu da última vez |
| **Chegando frio no projeto** | [`dossier.md`](dossier.md) | A leitura corrida do distrito inteiro, do nome até os relógios |
| **Escrevendo entre sessões** | `people/` · `places/` · `relations/` | As entidades e a teia. É onde a verdade mora |
| **Perguntando "isso é impresso?"** | [`provenance.md`](provenance.md) | A cópia única da linha impresso/inventado |

---

## O que tem aqui

| Pasta | O que guarda |
|---|---|
| [`people/`](people/README.md) | **Um arquivo por pessoa**, dezenove deles, com frontmatter tipado. Quinze mortais impressos, três Kindred e o agiota. `appearance.md` diz como cada um é de olhar |
| [`places/`](places/) | Os seis sites impressos, um arquivo cada, mais [`floor-plans.md`](places/floor-plans.md) — mapa do distrito, distâncias a pé e a planta de cada prédio, incluindo o subsolo |
| [`districts/`](districts/district.the-kettle.md) | O distrito em si: história, economia, a tese, e por que ele é uma zona livre |
| [`relations/`](relations/the-machine.md) | Duas teias. [`the-machine.md`](relations/the-machine.md) é a horizontal — quinze elos mortais — com [`map.md`](relations/map.md) derivado dela. [`the-operation.md`](relations/the-operation.md) é a vertical: o que o agiota é, e o que tem no porão |
| [`narration/`](narration/README.md) | Texto de leitura em voz alta, **em pt-br na raiz**, com os originais em inglês em [`narration/en/`](narration/en/README.md) |
| [`sessions/`](sessions/) | O que aconteceu, por noite. Uma sessão *refere* entidades; nunca as re-descreve |
| [`hooks/`](hooks/three-threads.md) | Três fios de abertura, mais [`the-blood-trade.md`](hooks/the-blood-trade.md) — a escada de gatilhos até o porão |
| [`player-guide/`](player-guide/where-players-fit.md) | O que os jogadores recebem: criação, a primeira noite, onde eles encaixam |
| [`reference/`](reference/rules-quickref.md) | Consulta rápida de regras |

---

## As quatro regras desta pasta

1. **`relations/` é a fonte para `people/` e `places/`.** Uma descrição de
   pessoa pode dizer *como alguém se apresenta*; nunca *o que essa pessoa faz
   com quem*. É o que mantém a corrente com uma cópia só.
2. **Impresso e inventado ficam separados em todo lugar**, e
   [`provenance.md`](provenance.md) é a cópia única de qual é qual. Uma pessoa
   pode atravessar essa linha — o Cal Bremer atravessou — e quando atravessa,
   registra-se **na pessoa**, listando quais campos impressos ainda conferem.
3. **Conteúdo inventado novo nasce em pt-br.** Citações impressas e vocabulário
   mecânico ficam em inglês, porque são evidência e são chaves.
   [`../docs/chronicle-model.md`](../docs/chronicle-model.md) §5.
4. **Nunca presuma que um arquivo pt-br é tradução do vizinho em inglês.** O
   commit `b4822eb` presumiu isso e apagou um capítulo inteiro de plantas que
   não existia em nenhum outro lugar. Foi recuperado em 2026-08-13 e só porque
   Matheus lembrava de um cômodo. **Antes de inventar um fato para esta
   crônica, grepe o histórico, não só a árvore.**
