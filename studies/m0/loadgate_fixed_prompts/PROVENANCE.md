# Provenance of the M0 fixed prompts and template example

Date: 2026-12-01. Written by a fresh Claude context running as Sonnet 5.5 (claude-sonnet-5-5), acting as the arbor-implementer.

## How the prompts were written

Each of the 32 prompts and the template example was composed individually, by me, from nothing but the text of the brief I was given. I read no repository file, worktree file, ADR, generator, evaluation item, dataset, `AGENTS.md`, `CLAUDE.md` or web page, and I ran no network command. I used no random generator, seed, pool, template expansion or copied text. The only tools used were a directory-creating shell command, file-writing and file-editing tools on my own draft file, and standard-library Python to count words and check the JSON. The first draft totalled 2,399 words, below the brief's range, so I lengthened ten of my own prompts by hand (fp04, fp06, fp12, fp14, fp15, fp16, fp17, fp23, fp25, fp32) and re-counted. The final files are copies of the edited draft (`drafts/`). All names are made up. The mechanical steps (word counting, JSON round-trip, hashing) are the only scripted parts.

Environment note: the write hook refused the base-checkout path and directed me to the worktree path, so the files are in the worktree copy of `experiments/_scratch/m0_fixed_prompts_20261201/`, not in the base checkout. (An empty `drafts/` directory also exists at the base-checkout path from my first `mkdir`.)

## Table (words = user message only; the 8 system messages add 88 words)

| id | user words | system message | kind of text |
|---|---|---|---|
| fp01 | 65 | no | plain description of a room (kitchen) |
| fp02 | 63 | no | description of a tool (jar-lid opener) |
| fp03 | 58 | yes | route to a bakery, narrated |
| fp04 | 78 | no | list request (balcony) |
| fp05 | 61 | no | short dialogue continuation |
| fp06 | 60 | no | how-to in numbered steps (hanging a picture) |
| fp07 | 43 | yes | definition (dictionary entry) |
| fp08 | 52 | no | comparison of two everyday things (blankets) |
| fp09 | 53 | no | short letter |
| fp10 | 120 | yes | summary of a made-up passage |
| fp11 | 52 | no | formal rewrite of a sentence |
| fp12 | 51 | no | continue a sentence |
| fp13 | 51 | no | naming parts of an object (umbrella) |
| fp14 | 68 | yes | schedule for a day |
| fp15 | 65 | no | non-code technical explanation (zipper) |
| fp16 | 67 | no | non-code technical explanation (dough rising) |
| fp17 | 72 | no | recipe outline |
| fp18 | 58 | no | directions inside a building |
| fp19 | 28 | yes | gentle refusal of an impossible request |
| fp20 | 55 | no | numbers and dates (choir announcement) |
| fp21 | 57 | no | punctuation variety (quote, parenthesis, colon list) |
| fp22 | 57 | yes | non-ASCII characters (accents, euro and pound signs, en dash) |
| fp23 | 61 | no | emoji |
| fp24 | 70 | no | short pipe table |
| fp25 | 51 | no | one line of JSON to explain |
| fp26 | 60 | yes | two short paragraphs |
| fp27 | 5 | no | very short |
| fp28 | 222 | no | long: story opening, continue |
| fp29 | 207 | no | long: meeting notes to newsletter |
| fp30 | 214 | yes | long: editor feedback on an introduction |
| fp31 | 203 | no | long: background for a retirement toast |
| fp32 | 57 | no | out-of-office reply |

## Self-check (measured by whitespace word count with standard-library Python; these are self-checks, not independent review)

- 32 prompts, ids fp01 to fp32 in order; JSON loads and round-trips byte-identically with `ensure_ascii=False`, indent 2, trailing newline. Measured.
- Exactly 8 have a system message (fp03, fp07, fp10, fp14, fp19, fp22, fp26, fp30); each has exactly one user message, last. Measured.
- Four long prompts of 150 to 250 words: fp28 (222), fp29 (207), fp30 (214), fp31 (203). fp10 (120) is a medium-length prompt, not counted as long.
- User message words: min 5 (fp27), max 222 (fp28); total user words 2,484; total including system messages 2,572. Measured.
- Non-ASCII: fp22 (é, ú, ë, Å, ã, €, £, en dash, accented names); emoji: fp23 (two). One pipe table: fp24. One JSON line: fp25. One very short prompt under 8 words: fp27 (5 words). Two paragraphs: fp26 (also fp05, fp10, and the long ones contain blank-line breaks).
- No reasoning puzzles, arithmetic or word problems, riddles, code to write or trace, multiple-choice, real-world recall questions, single-answer comprehension questions or NLI pairs. Judgement of the author; fp15 and fp16 ask for open-ended plain explanations, and fp10 asks for a free summary of a made-up passage. fp20 and fp24 contain numbers but ask for prose, not computation.
- Made-up names only; nothing harmful, private, political, or about real living people. No two prompts share a topic and none depends on another. Author's judgement.
- Template example: `template_example.json`, one system, one user, one assistant, one user message, each one or two sentences; contains an apostrophe (I'm, That's), a comma list (novels, cookbooks, and one café guidebook), question marks, and the accented character é in "café".
