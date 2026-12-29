# Sources

## Any country: start here

```bash
python3 "SKILL_DIR/scripts/sources.py"                    # every country and community group
python3 "SKILL_DIR/scripts/sources.py" Ireland            # one country
python3 "SKILL_DIR/scripts/sources.py" "British Empire" India Pakistan
python3 "SKILL_DIR/scripts/sources.py" --find cemetery    # by topic
```

It reads [Dan Munz's open list](https://gist.github.com/danmunz/85b7725536aed8730d5b7f25018d78c2): more than 1,000 sources in over 110 countries, plus groups by community (Jewish
diaspora, slavery and emancipation, Holocaust, British Empire, passenger lists...). Think of the country **as it was then**:
a family from Lviv may be under Poland, Austria, Ukraine and Galicia; one from Lahore under both Pakistan and India.

That list is wide, not deep. For Spain, for instance, it has seven entries and [spain.md](spain.md) has far more. So for each country also:

1. Read the FamilySearch wiki page for the **province or district**, not only the country: what exists, from when, where.
2. Search for the regional archive, the diocese or religious authority, the regional newspaper library, the local
   genealogy society, and a volunteer indexing project. **The regional index is often better than any big site.**
3. Find out three dates: when civil registration began, when religious registers begin in that town, and what was
   destroyed (war, fire, flood).
4. Write what you learn in `reports/country-name.md`. It serves every ancestor from there.

## Sites used in real research

"Tested" means that it was used for real work in December 2026. The rest are well-known starting points: check before relying on them.

| Source | What it is for | What we learned |
|---|---|---|
| [FamilySearch](https://www.familysearch.org) (free account). Tested | Images and indexes worldwide | Has four different doors, below |
| [Geneanet](https://www.geneanet.org). Tested | Trees by other people, strong in France, Spain, Italy | The free search **silently ignores** spouse and parent fields. Open the person: the result list is often wrong. A link needs the person in it (`&n=surname&p=name`), or it opens the author's front page |
| [Archives Portal Europe](https://www.archivesportaleurope.net). Tested | Catalogues of many European archives | Accents matter: the same town gave 25 results with its accent and 1 without. Search both ways |
| [Google Books](https://books.google.com), in the browser. Tested | Court reports, gazettes, directories, magazines | Refuses scripts. Asks for a CAPTCHA after some dozens of searches: keep it under 15 in a row |
| [Internet Archive](https://archive.org). Tested | Scanned local histories, church archive guides | Full text search errors out at times. That is not a zero |
| [matchID](https://deces.matchid.io), France. Tested | Everybody who died in France since 1970, with place of birth | Finds emigrants by home town. Misspells foreign towns |
| [Find a Grave](https://www.findagrave.com), [BillionGraves](https://billiongraves.com) | Graves, often with family next to them | Patchy outside the English-speaking world |
| [Arolsen Archives](https://collections.arolsen-archives.org) | Victims and displaced persons of Nazi persecution | Was down when tried |
| [WikiTree](https://www.wikitree.com) | One shared tree, better sourced than most | |
| [Matricula](https://data.matricula-online.eu/en/) | Parish books: Austria, Germany, Slovenia, Poland and others | |
| [Antenati](https://antenati.cultura.gov.it) | Italian civil records | |
| [Geneteka](https://geneteka.genealodzy.pl) | Polish index by volunteers | |
| [IrishGenealogy.ie](https://www.irishgenealogy.ie), [FreeBMD](https://www.freebmd.org.uk), [UK National Archives](https://discovery.nationalarchives.gov.uk) | Ireland and the UK | |
| [FIBIS](https://www.fibis.org), [Abhilekh Patal](https://www.abhilekh-patal.in) | British India; National Archives of India | FIBIS covers mostly Europeans in India |
| [1947 Partition Archive](https://www.1947partitionarchive.org) | Oral histories of Partition | Testimonies, not records |
| [Trove](https://trove.nla.gov.au), [Chronicling America](https://www.loc.gov/collections/chronicling-america/) | Newspapers: Australia, United States | |
| [JewishGen](https://www.jewishgen.org) | Jewish families, by town | |
| [CWGC](https://www.cwgc.org) | Commonwealth war dead | |

### Ireland, in short

The unit is the **townland and civil parish**, not the county: ask for them first. Civil records start in 1864 (non-Catholic
marriages in 1845). Most censuses before 1901 were destroyed, so 1901 and 1911 matter, and Griffith's Valuation (1847 to 1864) stands in for
the earlier ones. Many Catholic registers begin only around 1800 to 1830. County libraries often have the best free transcriptions.

### Soldiers and sailors

Ask for the service, rank, ship or regiment, medals and photos in uniform. National archives keep service records, usually by service
and period, and often restrict recent ones to next of kin. "In the navy, they say" may be the merchant navy: a different archive.

### South Asia, in short

Do not expect parish books. Look for: the family's own genealogist or temple records (pilgrimage priests at Haridwar and
other sites kept family registers by home village, many filmed by FamilySearch), land and revenue records by village,
school leaving certificates, caste or community association directories, old passports and ration cards, princely state and
British-era gazetteers and civil lists, and for Partition families, refugee and evacuee property files. The registers at Haridwar are mostly for the north. In the south look at
the state archives, village land records, temple and mission registers, and house-name customs. The big lists are thin and
colonial here, so the district and its own archive come first. Living memory is
worth more here than almost anywhere: record the village, tehsil, district, community and trade.

## FamilySearch: four doors

1. **Records search.** Only what is indexed. Search by exact place of birth with no name, too.
2. **Full text search.** Machine-read handwriting. `+"Surname Surname" +Town` with quotes and plus signs. Reads some books that
   are not indexed anywhere. Try surname first as well.
3. **Catalogue and images by place.** Most books are *images only*: no search finds them. Open the group and page
   through: `https://www.familysearch.org/en/search/film/GROUP?i=IMAGE`. Slow, and it breaks open branches that searching never will.
4. **The shared tree.** Anybody can edit it. Leads, not proof. Look at what is attached.

Titles can be wrong: one parish book was filed under the provincial capital when it belonged to a hamlet. Check the first page.
"Image Restricted" means the owner of the book closed it, not that it does not exist.

**Limits.** "We couldn't complete your search right now" is a rate limit (HTTP 429), not an empty result: stop, wait a few minutes,
and log it as `blocked`. "Unable to Display Image" is a stronger one that lasts hours. One reader at a time, batches of about ten
images with pauses, stop at the first failure.

## Good manners, and staying unblocked

- **A 403 to a script is not a dead site.** Many archives refuse scripts and open normally in the browser. Use the browser
  as a person would, at a person's pace. If it refuses there too, stop.
- Cache what you fetch, never ask twice, one request at a time.
- Logins are the user's. Never create an account or accept terms for them.
- Paid sites (Ancestry, MyHeritage, Findmypast): ask first whether they already have access; many public libraries offer it
  free. Look for the same collection on a free site before anybody pays.
- Send a site only the names of the dead.

## Other people's trees

Record the author of every tree you cite in `tree_authors`: public name, direct link, what they have, whether they cite sources.
They may be family. Do not look for them outside the site. "No known kinship" until something more than a surname joins you.
Messages: a draft, short, saying what you can share too, and sent only with the user's yes.
