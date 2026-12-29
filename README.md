# Family tree skill

Give [Claude Code](https://claude.com/claude-code) your name, your parents' names and whatever you remember, and it starts working out your family
history: who to ask, where to look, what is proven and what is only a guess.

It comes out of one real, long search into a family tree. Everything learned on the way is here: the
sources, the tools, the method and the mistakes. None of that family's data is.

![The tree page, with an invented family](assets/example.png)

## Start

Open Claude Code, paste this and fill in what you know. One line is enough.

```text
Install the skill from https://github.com/zzarcon/family-tree-skill and start my family tree with it.

My name is: 
My parents are: 
My grandparents, if I know them: 
Towns or countries they come from: 
Anything else I have heard: 

Tell me what you can find and what comes next.
```

Another day, to go on: `/family-tree`, or just "let's continue my family tree".

## What you get

- **A private folder** on your computer (`~/family-tree`) with your tree, the documents and a log of every search.
- **A page to look at**, `tree.html`. Click a person to see their family, their dates and where each fact comes from.
  Dashed cards are people who may be yours but are not proven.
- **What comes next**: questions for your grandparents ready to paste into a chat, certificates worth requesting, archives to write to.
- **A version to share** with the living hidden, when you ask for it.

It works for any country. Spain is covered in the most depth, because that is where the search that made this took place.

## Good to know

- **Ask your oldest relatives first.** Their memory is the one source that can disappear.
- It asks you before sending an email, filling in a form or paying for anything.
- Some sites need your own free account, above all [FamilySearch](https://www.familysearch.org). You sign in; it reads.
- Many archives only open in a real browser. Claude Code with [Claude in Chrome](https://claude.com/chrome) can read those pages for you.
- **Keep your family folder private.** It names living people. Never put it in a public repository.
- What you type and the pages it reads go through Claude, as in any conversation with it.
- It can be wrong. Before you tell the family that you descend from a pirate, open the source.

## What is inside

| | |
|---|---|
| [SKILL.md](SKILL.md) | What Claude follows |
| [Method](references/method.md) | How to work a person, a family and a dead end |
| [Evidence](references/evidence.md) | Proof, probability, namesakes, old handwriting |
| [Sources](references/sources.md) and [Spain](references/spain.md) | Where to search, and the traps of each site |
| [Requests](references/requests.md) | Letters to archives and registries, and how to interview a grandmother |
| [Helpers](references/helpers.md) | Subagents, browser, scans |
| [Lessons](references/lessons.md) | What went wrong, what worked |
| [scripts/](scripts) | `tree.py` (the tree), `sources.py` (sources by country), a reader for the València parish index, a PDF highlighter, OCR for Mac |

The scripts need Python 3.8 or later and nothing else. The PDF highlighter also needs poppler and Pillow.

<details>
<summary>Install by hand</summary>

```bash
git clone https://github.com/zzarcon/family-tree-skill ~/.claude/skills/family-tree
```

Then type `/family-tree` in a new session. To update: `git -C ~/.claude/skills/family-tree pull`.
To see the page with the invented family:

```bash
cd ~/.claude/skills/family-tree && python3 scripts/tree.py init /tmp/example --name "Nora Vale Finch" && python3 scripts/tree.py add /tmp/example examples/invented-family.json
```

</details>

<details>
<summary>Instructions for Claude, when somebody pastes the message above</summary>

1. If `~/.claude/skills/family-tree` does not exist, clone this repository there. If it does and is this repository, `git pull`.
   If it is something else, do not overwrite it: ask.
2. Read `SKILL.md` in that folder and follow "First session" right away, in this same session. No restart is needed.
3. Create the family folder outside the skill folder.

</details>

## Thanks

- [Dan Munz](https://gist.github.com/danmunz/85b7725536aed8730d5b7f25018d78c2), for the open list of sources by country that `sources.py` reads, and to everybody credited in it.
- [@Phocion10](https://x.com/Phocion10/status/1545791284694114304), for the thread on tracing a Spanish family from today to the 16th century.
- [autoresearch-genealogy](https://github.com/mattprusak/autoresearch-genealogy), [genealogy-research](https://github.com/sliday/genealogy-research) and
  [genealogy-agent-skills](https://github.com/ItIsCuthNotCup/genealogy-agent-skills), other genealogy skills well worth a look, with more on the United States, Italy and Ireland.
- The idea of auditing each parent link comes from N. Iacovino's paper-trail.
- The volunteers who index parish books. Without them there is no tree.

Found a source or a trap? Pull requests are welcome, with no data about living people.

[MIT](LICENSE)
