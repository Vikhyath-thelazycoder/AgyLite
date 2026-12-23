# 25 — Hallmark (overlap audit)

Date: 2026-12-23 · Status: **audited, not bundled; the owner decides.** Nothing from Hallmark is in Agylite.

**Recommendation: do not bundle Hallmark, and copy no rules from it now.** It does the job Taste already does, two of
its core rules contradict Taste's, and the gaps found in Taste's checks did not show up as faults in our saved pages. One
small idea is worth a free test later: checking pages at 1920 px (§4).

The rule from D-051 applies: **one owner per job.** Taste owns the look of a page.

## 1. Pin, license and scan

| Key | Repo | Pin | Files | License |
|---|---|---|---|---|
| `hallmark` | Nutlope/hallmark | `04977e1` (2026-11-11, version 2.0.0, 349 commits) | 860 | MIT |

Evidence: `docs/audit/evidence/candidates/` (pin, per-file hashes, scan). The scripts were searched and read in part, not
line by line. No telemetry, `eval` or self-update was found. Its text and page checker needs no packages and no network.

What would have to stay out if it were ever bundled:

- `install-hook.mjs` writes a hook into `~/.claude/settings.json`; `install.mjs` copies the skill into the home folder.
- `imagegen.mjs` sends prompts to a paid image service (Together AI) with the user's key.
- The skill looks for an MCP server (Inspo), which Agylite does not use, and carries a "Powered by Together AI" line.

The plan's description (22 themes, 65 gates) is out of date: 2.0.0 is a rewrite. Open Design's pinned repository also
holds Hallmark 1.0.0 under `plugins/community/hallmark`; we do not bundle that either.

## 2. Overlap, part by part

| Hallmark part | Who does this in Agylite | Verdict |
|---|---|---|
| Direction, themes, page shapes | Taste: dealt directions, 185 section blueprints | DUPLICATE |
| Rules against generated-looking pages | Taste: `lint` and `inspect`, finished only at 0 FAIL | DUPLICATE |
| `audit` and `redesign` | Taste "Redesign, restyle or review": before and after inspection, keeps routes, forms and data | DUPLICATE |
| Page anatomy by the visitor's job | Taste sections, UI UX Pro Max landing patterns, Elaya conversion | REFERENCE |
| Focus, form and loading states | UI UX Pro Max, Open Design, Astryx `system-states` | DUPLICATE |
| Photo list (755 Wikimedia Commons photos, 8 mentioning Portugal) | Taste finds pictures for the brief itself | REFERENCE |
| Image generation, install scripts, edit hook | none wanted | EXCLUDED |

**Conflicts.** Taste asks for at least 8 moving elements and 6 to 12 pictures. Hallmark allows one reveal and limits
pictures to about a third of the page. Hallmark also requires its own stamp in the CSS. An agent given both cannot
satisfy both.

**Size.** `SKILL.md` is 18 KB and `gates.md` 39 KB. Taste's core is under 8,000 characters (D-059).

## 3. The checks Taste lacks, against our own pages

46 saved pages from the two `design` test rounds (22 November and 22 December 2026) were searched with simple text
searches. The contrast row uses the inspector results stored with 44 Agylite pages from six test runs since 4 November.

| Hallmark check | What our pages show | Verdict |
|---|---|---|
| Visible focus style (26a) | present somewhere in the code of 46 of 46 pages | no need shown |
| Contrast as a hard fail (40) | 1 of 44 pages flagged, and Taste already fails that one | no need shown |
| Fake "Sent!" message (70) | none on the 12 Agylite landing pages; Taste sends forms to `mailto:` | covered |
| Wide screens (44d) and wrapped buttons or menus (49a) at 1920 px | not measured; Taste inspects 1440, 768 and 390 px | possible gap |
| Repeated facts (69), word budget (58), stock email close (85), counting marks (82) | not measured; matters of style | leave out |

Limits: finding a focus style in the code does not prove every control has a good one. Hallmark's own checker was not
run on our pages, and no comparison of Hallmark with other skills was found in its repository. So this audit does not
show which of the two makes better pages. Only a paid test could.

## 4. Options for the owner

1. **Close it (recommended).** Keep this record and the pin. Cost: none.
2. **Add a 1920 px check.** First inspect saved pages at that width, which is free, and add the check only if it finds
   real faults.
3. **Paid comparison, Hallmark against Taste.** Worth it only if replacing Taste is a real option. Estimate the cost
   first.
