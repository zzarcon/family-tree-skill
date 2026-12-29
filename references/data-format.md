# tree.json

One file holds everything. Change it with `tree.py add FOLDER file.json`, which merges by `id`, refuses broken
data, checks and rebuilds the page. Send only what is new or changed. Lists such as `evidence` grow; other
fields are replaced; `null` removes a field.

```json
{
  "people": [
    {
      "id": "rosa",
      "name": "Rosa Example Sample",
      "sex": "f",
      "father": "tomas",
      "mother": "ines",
      "partners": ["pablo"],
      "born": {"date": "1874-03-08", "place": "Exampleton"},
      "died": {"date": "c. 1960", "place": "Exampleton"},
      "status": "proven",
      "note": "Ran the bakery on the square.",
      "evidence": [
        {
          "text": "Birth record: daughter of Tomás and Inés, both of Exampleton. Names the four grandparents.",
          "source": "Civil registry of Exampleton, births 1874, no. 31",
          "url": "https://...",
          "file": "documents/rosa-birth.jpg"
        },
        {"text": "Moved to the coast after the war.", "told_by": "aunt Clara", "date": "2026-01-12"}
      ]
    },
    {
      "name": "Julián Example",
      "sibling_of": "tomas",
      "status": "maybe",
      "probability": 65,
      "for": ["Same street in the 1880 land list"],
      "against": ["Common surname in the town"],
      "settle": "His death record, about 1900 to 1915, naming his parents"
    }
  ],
  "leads": [
    {"name": "Pedro Example", "near": "tomas", "grade": 1, "why": "Same surname and town, 1712. No link shown.",
     "source": "...", "url": "...", "next": "Read his marriage record", "state": "open"}
  ],
  "places": [
    {"name": "Nextvillage", "region": "...", "country": "...", "why": "Inés was born there",
     "look_for": "Baptisms from 1850", "state": "Not searched. Books survive from 1799"}
  ],
  "tree_authors": [
    {"name": "public user name", "url": "link to the exact person", "has": "Four generations of Examples, cites no sources",
     "kinship": "none known", "contacted": "not yet"}
  ],
  "questions": [
    {"for": "Grandma Ana", "text": "What was your grandmother called, and which town was she from?", "why": "Opens the Nextvillage line"}
  ],
  "searches": [
    {"date": "2026-01-14", "where": "FamilySearch, full text", "query": "\"Example Sample\" 1860 to 1900",
     "result": "empty", "control": "\"Garcia\" same town: 31 hits", "note": "..."}
  ],
  "next": [
    {"title": "Request the literal death record of Tomás", "priority": 1, "who": "user", "why": "Names his parents", "state": "open"}
  ]
}
```

- **ids** are made from the name if you leave them out. Give direct ancestors a short one. The user is `me`.
  Two people with the same name get different ids: `add` never merges by name.
- **To change or close something, send its `id`,** which `status` prints: `{"questions": [{"id": "...", "answer": "..."}]}`,
  `{"next": [{"id": "...", "state": "done"}]}`. Without the id you create a second one.
- **`father` and `mother`** hold ids. Siblings appear on their own when they share a parent; use `sibling_of` when the
  parents are unknown.
- **Dates:** `1874-03-08`, `1874`, `c. 1874`, `before 1860`, `1871..1873`. Say in the evidence when it was calculated.
  Leave it out if unknown: the page shows a rough estimate marked as calculated.
- **`living`:** `true` or `false`. Without it, anybody with no death and born in the last 110 years counts as living.
- **`status`:** `proven`, `family`, `maybe`, `implied` (see evidence.md). `proven` needs evidence with a `source`.
- **Search `result`:** `found`, `empty` (with a `control`), `blocked`, `partial`.
- **Lead `grade`:** 3 probably family, 2 could be, 1 only the surname or the town. `state: "closed"` needs a `reason`.
- **`next.who`:** `claude` or `user`. **`state`:** `open`, `waiting`, `done`.
- **`decisions`** on a person: `[{"date": "...", "by": "...", "text": "Accepted as brother of Tomás"}]`.
- **`meta.labels`** translates the page: `{"meta": {"labels": {"tree": "Árbol", "father": "Padre"}}}`. The names are at the
  top of the script in `assets/tree-template.html`. `meta.share_title` is the title of the shared version.
- **`files`** are relative to the family folder. Cover ID numbers and fingerprints in the copy that the page shows.
