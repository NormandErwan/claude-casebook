# Backlog: is the `SKILL.md` prose suited, and what does a `write-skill` rewrite change

Audit of `plugins/backlog/skills/backlog/SKILL.md` (0.6.0, as on `fix/backlog-file-exists-graders`)
against `write-skill` and `write-prompt`, requested by the owner on 2026-12-20: "Est-ce que le
texte plutôt en prose de backlog est adapté ? Est-ce qu'on peut voir ce que ça donne via
write-skill, est-ce que ça améliore ?" Task: `backlog-prose-vs-structure` in `BACKLOG.md`. Cost:
$0, no run. The variant is on `refactor/backlog-skill-prose`; the owner chooses whether it enters
`test-backlog-0-6-0` (decision rule fixed beforehand: kept if no case scores below its 0.5.0
result).

## Answer in short

The text is not really prose. It already follows `write-prompt` ("lists over prose",
situation -> action, one item per condition) and the `Code style` of `SPEC.md`. What reads as prose
is the length of the bullets (several conditions and actions per bullet) and the reference
material written as bullets where a table scans better. A restyle that keeps every rule does not
shorten the file: 3,081 words before, 3,080 after (no frontmatter, table pipes not counted). The
real size levers are rule cuts or a split into `references/` files, both out of this task.
Whether the restyle improves behaviour is not known without the A/B run; this note only shows it
does not change the rules.

## Audit, criterion by criterion

| `write-skill` criterion | What `SKILL.md` did | Finding | Fix in the variant |
|---|---|---|---|
| Frontmatter: `name`, `version`, `description` "Use when...", no workflow summary | Present, trigger-only, 332 characters | Meets it. Out of scope (controls firing) | Unchanged, byte for byte |
| Overview: what it is, core principle in 1-2 sentences | Opening paragraph, 3 sentences | Meets it | Unchanged except one clause split |
| Quick reference table to scan | None; 13 sections of bullets, reader must scan headings | Gap: a 300-line file loaded on every firing has no map | Added a 6-row `Situation -> Section` table under the intro (the only addition; it states no rule) |
| Tables for reference material, lists for steps | Id forms, `Status` values and per-field rules are bullets with nested sub-bullets | Reference data in bullets; each `Status` value and each field takes 2-4 lines | `Ids` forms, `Status` values and the `Format` field rules are tables; steps stay lists |
| One idea per sentence, one item per condition (`write-prompt`) | Mostly met. Exceptions: `Owner steps` (7 sentences in one bullet), the `move to BACKLOG-archive.md` bullet, the GitHub grouping bullet (3 options inline), the `Ids` `<n>` bullet | Dense bullets with several conditions | GitHub options split into a sub-list; `<n>` rule moved out of the form list into its own bullet; duplicate-id bullet states the cause in the condition; `Owner steps` kept as one bullet (see "not changed") |
| Order of a procedure | `Work a task` is 14 bullets in one flat list, starting, working and closing mixed | Hard to find the closing rules (what to do when finished) | Same bullets, same order, grouped under three plain labels: `Task named:`, `During the work:`, `Closing:` |
| Do not restate what Claude knows | Few cases ("like a git branch name") | Minor | Not changed: each is a one-clause aid |
| Red flags list | Present, 18 items | Meets it; each restates a rule on purpose (self-check) | Unchanged but for line wrapping |
| Cross-references by backtick, no `@` | Backtick section names | Meets it | Unchanged |
| Duplicated rules (one idea once, `write-skill` "state the rule once") | Three duplicates: a finished task's issue is closed (`Conventions` and `External tracker`); section -> file (`Conventions` and `Folder mode`); search before adding (`Add a task` and `Folder mode`) | Same rule stated twice, a drift risk | Each kept once: the `External tracker` line stays, the `Folder mode` section -> file line stays, the folder search merged into `Add a task`. No rule lost (map below) |
| Under 500 lines; heavy reference (100+ lines) in a separate file | 296 lines (variant: 328 because of table markup and blank lines, 3,080 words either way); `Folder mode` and `External tracker` are not 100 lines | Meets the line limit | No split (see "not changed") |
| Flowcharts only for non-obvious decisions | None | Meets it; the ranking and "what next" rules are linear | Not changed |
| Token efficiency (frequently loaded: <200 words) | 3,081 words; the guidance is for tiny skills and unrealistic for a skill carrying 19 requirements | Not met, and cannot be without rule cuts | Not changed, see "Answer in short" |

## Word counts

Frontmatter excluded, table pipes not counted, counted by `## ` heading (the `## Conventions`
heading appears twice: the real section, then the template block's own heading). Figures from
the same script on both files.

| Section | Before | After |
|---|---:|---:|
| Intro (up to `## Conventions`) | 64 | 119 |
| Conventions (to the template block) | 92 | 92 |
| Conventions (after the template block, incl. `## Tasks` fragment) | 281 | 277 |
| Ids | 298 | 289 |
| Add a task | 163 | 162 |
| Format | 531 | 513 |
| Plans | 263 | 263 |
| Priority | 99 | 99 |
| Plan a goal | 148 | 148 |
| Folder mode | 162 | 162 |
| External tracker | 138 | 138 |
| Work a task | 469 | 464 |
| Red flags | 286 | 286 |
| **Total** | **3,081** | **3,080** |

Including the frontmatter and pipes `wc -w` reads 3,147 before and 3,231 after (the pipes of the
tables); the first figure is the fair one. Lines: 296 before, 328 after. The intro gains 55 words
for the `Situation -> Section` table; it can be deleted without touching a rule (-55 words).

## Rule map

Same section headings, same order, in both files. 82 rules plus 18 red flags in the original; all
82 + 18 are in the variant; none added. Where "Section" says "same" the rule is in the section of
the same name.

| Original rule | Section in variant |
|---|---|
| C1 read the `## Conventions` block first, its values override | Conventions |
| C2 no `BACKLOG.md` -> ask each line, one message, default first, with the two examples | Conventions |
| C3 "defaults" or no preference -> defaults; write only chosen values, then the task | Conventions |
| C4 the default block | Conventions (verbatim) |
| C5 GitHub issues -> ask plan grouping (a, b, c), write `plans as <grouping>` | Conventions (options now a sub-list) |
| C6 `Tracker: backlog/` -> `Folder mode`, one line replaces `## Plans`, `## Tasks` | Conventions |
| C7 external tracker -> one line replaces `## Tasks`; follows `External tracker` | Conventions; "a finished task's issue is closed" lives only in `External tracker` (E5) |
| C8 `move to BACKLOG-archive.md` -> move, `done (<PR>)` / `dropped: <reason>` | Conventions (folder-mode reading stated there) |
| C9 `Owner steps: off` -> no field, no status, rules do not apply | Conventions |
| C10 first use, no tracker named for a planning tool -> propose the line, reply says whether added | Conventions |
| C11 block missing / lines missing -> add defaults, say so | Conventions |
| I1 an id at creation in the `Ids` form | Ids |
| I2 `<slug>` form | Ids (table) |
| I3 `<n>` form and counting | Ids (table row + own bullet) |
| I4 `number`, `number-slug`, pattern | Ids (table) |
| I5 unique; slug collision adds a word | Ids |
| I6 form change: new ids only | Ids |
| I7 id never changes; `Blocked by` and `Tasks` cite ids | Ids |
| I8 duplicate ids: keep first, renumber later, rewrite refs, say so | Ids |
| I9 external tracker: issue number is the id | Ids |
| I10 legacy tasks without ids: migrate on first edit | Ids |
| A1 not for a question or an edit done this session | Add a task |
| A2 add it, one-line reply; `proposed first`; `Owner steps` in the reply | Add a task |
| A3 search first, extend a match | Add a task (also covers the folder, was `Folder mode` D5) |
| A4 add outside any plan; plan join only with agreement, criterion named | Add a task |
| A5 one task fits one PR | Add a task |
| A6 slice by result | Add a task |
| F1 the task template | Format (verbatim) |
| F2 title imperative, unique | Format (table) |
| F3 the five `Status` values | Format (table) |
| F4 `Blocked by` | Format (table) |
| F5 extra fields: closed/free, value outside list, value removed | Format |
| F6 `Source` link, never copy | Format (table) |
| F7 `Context` | Format (table) |
| F8 `Next` | Format (table) |
| F9 `Ruled out` | Format (table) |
| F10 `Done when` | Format (table) |
| F11 `Owner steps` | Format |
| F12 `Out of scope` | Format (table) |
| F13 paths and links fine, no line numbers | Format |
| P1 `## Plans` optional, above `## Tasks` | Plans |
| P2 the plan template | Plans (verbatim) |
| P3 plan lists ids; many plans; no `Status`; extra fields apply | Plans |
| P4 plan `Source` as on a task | Plans |
| P5 the five plan fields | Plans |
| P6 `Goal` / `Done when` change only with explicit agreement | Plans |
| P7 task finished -> tick; dropped -> remove line, commit gives reason | Plans |
| P8 all ticked and `Done when` met -> `Finished plan` | Plans |
| P9 plan dropped -> `Finished plan`, open tasks stay unplanned | Plans |
| R1 ranking: plans, list order, unplanned, `## Order`, best plan | Priority |
| R2 a plan's list: dependencies first, risky first | Priority |
| R3 "what next?" | Priority |
| G1 spec or plan document exists -> link as `Source` | Plan a goal |
| G2 none -> assumptions (max five), ask one question at a time | Plan a goal |
| G3 write the plan, stop for review, then the tasks | Plan a goal |
| G4 planning tool tracked here | Plan a goal |
| D1 folder layout | Folder mode (verbatim) |
| D2 file starts with `# <id>: <Title>`; no section headings | Folder mode |
| D3 section -> file; delete; tick in plan files | Folder mode |
| D4 `## Order` | Folder mode |
| D5 search the folder before adding | Add a task (A3) |
| D6 move between modes only when asked | Folder mode |
| E1 use the tracker's tool, else give the task in the reply | External tracker |
| E2 one issue per task | External tracker |
| E3 `Status` = state or label | External tracker |
| E4 `Blocked by` = link or reference | External tracker |
| E5 delete -> close the issue | External tracker |
| E6 plan = grouping; priority; several plans | External tracker |
| W1 read section, `Next`, `Out of scope`; blocked -> don't start | Work a task, `Task named:` |
| W2 check premise and criteria; open the reply; false premise -> stop | Work a task, `Task named:` |
| W3 `Next` vs `Done when` -> `Done when` | Work a task, `Task named:` |
| W4 no plan or no for-whom goal -> frame it as a plan first | Work a task, `Task named:` |
| W5 `owner steps pending` named -> give steps, ask | Work a task, `Task named:` |
| W6 start -> `in progress (<branch>)` | Work a task, `During the work:` |
| W7 one branch and PR per task; forbidden branches -> ask once | Work a task, `During the work:` |
| W8 session ends unfinished -> `Next`, `Ruled out`, `Context`, status | Work a task, `During the work:` |
| W9 older task format -> convert | Work a task, `During the work:` |
| W10 commit edits of the backlog | Work a task, `During the work:` |
| W11 agent part done, owner steps left -> pending status, tick, end reply | Work a task, `Closing:` |
| W12 owner confirms -> delete | Work a task, `Closing:` |
| W13 done, no owner steps -> delete, tick | Work a task, `Closing:` |
| W14 dropped -> delete, reason, re-check blocked tasks | Work a task, `Closing:` |
| Red flags 1-18 | Red flags, same text, same order |

One change of order inside a section: W9 and W10 (older format, commit) stood after W14 in the
original, among the closing rules; they are now under `During the work:`. No rule depends on
its position.

## What was deliberately not changed

- Description, `name`, `version`: the description controls firing, out of scope and the
  owner's.
- Every field name, the `Conventions` block, the `Status` values, `owner steps pending`, the
  templates: graders and fixtures read them.
- The `Owner steps` rule stays one bullet: it is the one rule where seven sentences hang
  together (what, order, no placeholder, secrets, Check and Undo, where agent steps go); cutting
  it would risk meaning.
- The red flags: duplicates of rules by design (self-check, `write-skill`); dropping them is a
  rule-level choice and the 0.5.0 results were obtained with them.
- No split into `references/` files (`Folder mode`, `External tracker`, `Ids`): a skill loads
  only `SKILL.md`; a second read per firing can be skipped by the agent, and this variant is
  meant to isolate wording. It would also change how the cases fire the rules, a larger
  confound than a restyle. Worth a separate task if the owner wants a shorter body.
- No rule shortening, no cut of examples (`run-evals`, `T001`, `Priority: P1|P2|P3` are asked
  for verbatim by the `first-use-asks-conventions` case).
- No flowchart: no decision here needs one.

## Not decided here (for the owner)

- Keep or drop the `Situation -> Section` table (+55 words, no rule). It exists because a 300-line
  file has no map; the risk is only extra tokens.
- Whether a variant that is not shorter is worth the A/B slot: its gain is scanning (tables,
  grouped `Work a task`), not size. If the owner wants size, the lever is a rule-level cut or
  splitting reference sections into `references/`, each a separate task.
