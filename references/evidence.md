# Evidence

## The four states of a person

| `status` | Meaning |
|---|---|
| `proven` | A document you have read names this person **and** ties them to the family |
| `family` | A relative said so. Real evidence, open to correction |
| `maybe` | Could be ours. Shown dashed, with reasons |
| `implied` | Must have existed, name unknown. Only when the gap itself says something, such as a known surname or known parents |

A document that proves somebody existed does not prove they are yours. The link is what needs proof.

## Weighing a paper

- **How close is it to the event?** A birth record is strong on the birth and weak on the grandparents' home town.
  A death record is strong on the death and weak on the birth: the person who knew is dead.
- **Who gave the information,** and did they have a reason to know?
- **Original, copy, index, or somebody's tree?** An index is somebody's reading. Go to the image when there is one.
  Say in the evidence which one you read.
- **Copies do not add up.** Ten online trees repeating a claim are one voice if they copy each other. Look for the
  first and see what it cites.
- **An online tree with no source is a lead.** So is an AI transcription, a search snippet and an automatic hint.

## Same name is not same person

In a small town five people can share a full name at the same time, and cousins are named after the same
grandfather. Before joining a record to a person, check **town, age, spouse, parents, job**. Two that match and none
that clash is `maybe`. Test the opposite: what if there were two of them?

A father and son with the same full name is common. So is a dead child whose name was given to the next one.

## Probability

Every good `maybe` gets a `probability` from 0 to 100, with `for`, `against` and `settle`. It is an estimate: call it that.

- 90 or more: only a formality is missing. Still not proven.
- 60 to 89: name, place and time fit, nothing clashes.
- 30 to 59: fits, but so could others.
- Under 30: surname and area. Better as a lead than as a person.

Rival candidates for one place cannot add up to more than 100. **When a new paper appears, revise the number and
the reasons,** not only the text. If the user accepts somebody, write it in `decisions` with the date and who
decided. Their acceptance does not turn it into `proven`.

## Control searches

A zero only counts if the search works. Before writing `empty`:

1. Search something you **know** is there: another person in the same town and years. If that gives zero too, the
   site is failing or does not cover the place. Result: `blocked` or `partial`.
2. Where filters look odd, search a made-up word. If it returns thousands, the filter is being ignored.

Write the control in the search log. Even a good zero means "not in this index", never "did not exist".

## Reading old handwriting

- Transcribe exactly first, with [brackets] for doubtful letters. Interpret afterwards.
- Compare doubtful letters with the same clerk's other words on the page.
- For any name that matters, do a **second blind reading**: a subagent sees the image and is asked to transcribe it,
  without being told what you expect. If the two differ, it stays doubtful.
- Read the whole record, the margins too. Marginal notes carry later marriages, deaths and corrections.

## The sceptic's pass

Now and then, and always before the user prints or shares the tree:

- `tree.py check` lists impossible dates and parent links that no document covers. Start with the links nearest the
  user: everything above a wrong link is somebody else's family.
- Give a subagent the links and the sources and ask it to break them, not to confirm them.
- Correct mistakes openly: what it said, what it says now, why. Do not delete a rejected candidate; close it with the
  reason, so nobody chases it again.

## Contradictions

Keep both versions in the evidence, say which one you use and why. Ages in old records are rounded and often
wrong by several years. A registration date is not a birth date. Family memory mixes generations: when a name repeats,
ask "which one?" before placing anybody.
