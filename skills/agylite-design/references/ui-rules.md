# The owner's UI rules (D-067)

Every page, app screen and component follows these, in any stack. They win over a skill's own style rules. In an app
that already has a look, apply them to what you touch and ask before you restyle the rest.

| # | Rule | How it is checked |
|---|---|---|
| 1 | **Hierarchy.** One clear first thing on each screen, then a second, then the rest | By eye: blur the screenshot; the first thing must still be obvious |
| 2 | **8px grid.** Paddings, margins and gaps are 8, 16, 24, 32, 48, 64 …; 4px only inside a component | `agylite design check` |
| 3 | **Four font sizes** in the whole app: display, heading, body, small | `agylite design check` |
| 4 | **Layered glass.** Panels float over the background | Presence: `agylite design check`; quality by eye |
| 5 | **Ambient light** behind the whole page | Presence: `agylite design check`; quality by eye |

## 1. Hierarchy
- Decide the one thing before the layout: a number, a headline, an action. It gets the most size, weight and space.
- Use size, weight, ink strength and space, in that order. Colour marks the one main action, not importance in general.
- With four sizes, weight does much of the work: a 16px label at 600 and its text at 400 are two levels.
- Related things sit closer together (8 or 16px) than unrelated ones (32px or more).

## 2 and 3. Tokens
```css
:root {
  --space-1: 8px; --space-2: 16px; --space-3: 24px; --space-4: 32px; --space-6: 48px; --space-8: 64px;
  --text-display: clamp(40px, 6vw, 72px); --text-heading: 24px; --text-body: 16px; --text-small: 14px;
}
```
A size that changes on a phone is still one size: change the token in the media query. Line heights sit on the grid too
(24px for 16px text). Icons and controls are 16, 24, 40 or 48px high.

## 4. Layered glass
Three layers: the lit background, glass panels, and one stronger layer for what opens above them (menu, dialog). Never
glass inside glass: a child of a panel is a plain tint.
```css
.glass {
  background: rgb(255 255 255 / .64);
  -webkit-backdrop-filter: blur(24px) saturate(1.4);
  backdrop-filter: blur(24px) saturate(1.4);
  border-radius: 24px;
  box-shadow: inset 0 1px 0 rgb(255 255 255 / .8), 0 16px 40px rgb(0 0 0 / .1); /* taste-skill-ignore: glass */
}
@media (prefers-reduced-transparency: reduce) { .glass { background: #fff; backdrop-filter: none; } }
```
- Dark theme: fill `rgb(255 255 255 / .08)`, top edge `rgb(255 255 255 / .16)`, shadow `rgb(0 0 0 / .4)`.
- Text on glass keeps 4.5:1 at the worst point behind it. If it does not, make the fill more solid, not the text bigger.
- Blur is slow on weak phones: a handful of panels on screen, never one per row of a long list.

## 5. Ambient light
One fixed layer behind everything, two or three large soft lights in tints of the accent and the ground colour.
```css
body::before {
  content: ""; position: fixed; inset: 0; z-index: -1; pointer-events: none;
  background: radial-gradient(60% 50% at 15% 0%, var(--light-1), transparent), radial-gradient(50% 50% at 90% 20%, var(--light-2), transparent); /* taste-skill-ignore: ambient light */
}
```
- Put the ground colour on `html`, so the light is not hidden behind `body`.
- You notice the mood, not the shape: no hard edge, no visible circle, no rainbow. No violet or indigo by default.
- Still, or a slow drift of `transform` that stops under `prefers-reduced-motion`.

## What goes with them
- One accent colour, one grey family, two typefaces at most.
- Nested corners fit: inner radius = outer radius minus the padding between them.
- One icon set, one stroke width.
- Every control has hover, focus, pressed and disabled states; every data view has loading, empty and error states.
- Motion of 150 to 250 ms on `transform` and `opacity`, and a reduced-motion version.

## Checks and exceptions
- `agylite design taste lint` still fails every gradient and shadow (its glass warning is expected). Only the glass and
  ambient light lines carry the `taste-skill-ignore` comment.
- Native apps use the platform's material (SwiftUI `glassEffect` or `.ultraThinMaterial`) and the same scale and grid.
- An exception the owner approved goes in DESIGN.md front matter; the first check that uses it records the decision:
```yaml
design_check_overrides: {type_sizes: 6, off_grid_spacing: 3, missing_glass: 1, missing_ambient_light: 1}
```
