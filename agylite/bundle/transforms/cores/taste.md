# tasteskill v2 (core)

This core is enough to start. The full text of every step is in the section files at the end: open one when you reach
that step. Taking ornaments away is half the job; the other half is substance: large type, whole fields of colour, real
pictures of this subject's world, and full content in every section.

**Which work is this?**
- **A page** (landing, marketing, portfolio, product, event) follows the run below.
- **An app screen** (dashboard, admin, settings, inbox, editor) does not: read `references/app-screens.md` whole and
  follow its own run, draw (`--app`), rules and `inspect --app`.
- **One component or section:** skip the draw, match the design around it, apply the house rules, inspect the result.
- **Redesign, restyle, review, or an existing brand:** read `SKILL-special-cases.md` first. A review stops at findings.
  Keep the stack, routes, forms, data and content.

Run commands from the project's root. The scripts need Node 22+ and Chrome.

## The run

1. **Read the brief and the project.** Find what is real: audience, the one action, stack, brand, and which pictures
   exist. List 8–12 things that belong to this client and to no competitor (name, street, numbers, limits, materials,
   rituals). If the brief is vague, state your reading in one line; ask only when a missing fact blocks the work.
2. **Argue.** One claim with its proof per section. Delete a section that has no claim.
3. **Draw the direction, do not invent it.** `agylite design taste draw --list sectors` and `--list roles` give the values:
   ```bash
   agylite design taste draw --sector <sector> --brief "<one line>" --sections <roles in order> \
     [--tone <tone>] [--have <assets that exist>] [--keep palette,type] --options 3
   agylite design taste draw <same arguments, without --options> --direction <chosen id>
   ```
   Choose the one that can carry something only this client has, and adopt its sheet. Redraw a slot (`--redraw <slot>`)
   only for a reason you can state. An existing brand: `--keep palette,type`.
4. **Find the idea.** "On this page, [something of the subject] becomes [the device the direction calls for]." If the
   nearest competitor fits the sentence, it is not an idea yet. Add one live thing the visitor can do: real content,
   works with a thumb, plain fallback without script.
5. **Write all the words first.** One supporting sentence under the headline, one primary action as a real button on the
   first screen. The first screen says what this is (event: when and where; product: what it costs or does). Every
   section carries its full information: where the brief leaves a gap (what each room is like, a menu, times), write
   sample details and list them in the report, never "coming soon". Never invent customers, quotes, reviews, press,
   logos or statistics.
6. **Build it still, without motion.** Tokens, then the hero at desktop and phone width, then each section from its
   blueprint, with the idea in every one. Then the live thing, dealt scroll scenes, links, focus, alt text and a real
   phone layout.
   **At least four real pictures, usually 6–12, also when the client has none and when the direction works without
   them.** Use the project's own, or generated ones, or find the world around the client (its coast, street, trade,
   material): `agylite design taste assets "<query>"`, the same command with `--get <ref>` saves one to `assets/`, with
   `--credits` prints the footer credit. Choose pictures of this place or trade, not a look-alike from elsewhere, and
   never present one as the client's own room, product or people. A caption says what the picture shows, the credit
   sits small in the footer. The page itself never says what a picture is not, that photos are missing or that text is a
   placeholder: that goes in the report. SVG drawings do not count.
7. **Gate.** Fix every FAIL; an explanation does not close one (`few-pictures`: go and find pictures). Defend each WARN
   in one sentence or fix it. Never hide things from the inspector.
   ```bash
   agylite design taste lint <source files or folder>
   agylite design taste inspect <url or path/to/index.html>
   agylite design taste scenes <url or path>     # only with scroll scenes
   ```
8. **Look.** Open every screenshot it lists, critique with `references/critique.md`, fix the top three problems, inspect
   again. Three rounds at most.
9. **Move.** One signature move, a staggered entrance for the parts of every section, feedback on every control, one
   moving picture. Transform and opacity only, with a `prefers-reduced-motion` fallback; content never stays hidden if
   the script fails. The inspector fails a page with under eight moving elements. Inspect again.
10. **Report** the direction and redraws, the idea, the live thing, the last critique scores, what still falls short,
    picture credits and sample content to replace. Do not claim a check you did not run.

## House rules (the inspector measures them)

**The owner's UI rules come first. Every page and app screen has all five, and they win over the section files and the
dealt sheet** (CSS: `agylite design rules`; check: `agylite design check`):
1. Hierarchy: one clear first thing on each screen, by size, weight and space.
2. Spacing on the 8px grid; 4px only inside a component.
3. Four font sizes in the whole app.
4. Layered glass panels that float; text on them keeps 4.5:1.
5. Ambient light behind the whole page.

- Headlines two lines or fewer at every width: cut words, then widen, size last. A longer statement is a `<p>` or
  `<blockquote>` of 36px or less.
- One `h1` on the first screen that says what this is; a heading on every section.
- Equal outer margins; no section huddled on one side; no blank stretch over half a screen; sections 120–240px apart on
  desktop; neighbouring sections never share a layout.
- One ground, one ink, one accent: the dealt palette. Never cream with terracotta or rust, never violet or indigo. Text
  in full ink, 16–20px, 45–75 characters a line.
- Two typefaces at most, left-aligned.
- None of these: labels or pills above headings; monospace outside code; 01/02/03 numbering; hairlines or outlined
  boxes; gradients, shadows and glows (except the glass, the ambient light and a scrim under text on a photo); tiny
  uppercase labels; icon-topped cards or rows of identical cards; emoji; blobs; fake dashboards; a styled accent word.
  Inside a 3D canvas the `agylite/design-three-d` guide decides light, glow and shadow; the page around it keeps these
  rules, real pictures included. Real code, tables, form fields and interface fragments marked `data-ui` keep their own conventions.
- Fill the space with scale, content, a picture of this subject or flat colour, never with another ornament.
- Nothing on top of a headline. Buttons flat, square or fully round. Never fake a payment form.

## Finish line

`agylite design taste inspect` shows 0 FAIL at 1440, 768 and 390 on the final version; every screenshot was opened after the
last change; a stranger can say in five seconds what this is and what to do; the last critique is written down;
`agylite verify` passes. If Chrome, Node 22 or the network is missing, do what is left and say so in the report.

## Sections (same folder; open one when you reach it)

- `SKILL-overview.md`: why the method works; a page or an app screen; a product page that shows its app.
- `SKILL-decide.md`: steps 1–5 in full. Read before the draw on a new page.
- `SKILL-build.md`: step 6 in full: picture sources, scenes, fullness, the frame. Read before building a new page.
- `SKILL-finish.md`: steps 7–10 in full. Read when the gate or a critique round gives you trouble.
- `SKILL-rules.md`: every house rule with what to do instead, and the laws of type, space, colour, imagery, components.
- `SKILL-special-cases.md`: brand, redesign, restyle, review, component, no backend, no Chrome, no network; and the list
  of all reference files, scripts and assets.
