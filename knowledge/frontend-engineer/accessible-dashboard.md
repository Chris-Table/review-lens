# Accessible static dashboard

Checked 2026-11-30.

## Rules and how the site applies them
- **Use of colour (WCAG 1.4.1):** colour must not be the only way information is conveyed.
  Sentiment segments have written names, signs (+, =, -) and counts; negative bars are hatched.
- **Reflow (WCAG 1.4.10):** content works at 320 CSS px wide without two-direction scrolling, except
  content that needs a two-dimensional layout. Grids use `minmax(0, ...)`; wide tables scroll in their own
  focusable box.
- **Source filter:** a radio group moves with Tab and arrow keys (APG). We use native radio inputs in a
  `fieldset` with a `legend`, so the browser supplies that behaviour.

## Our choices (not from the sources)
- Data reaches the page through text nodes or `textContent` only.
- Bars are decorative (`aria-hidden`); every value is also text.
- Each data file loads separately, with its own loading, error and retry state.

## Unverified
- No screen reader, keyboard, 375 px or contrast test has been run in a real browser yet.

## Sources
- https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html
- https://www.w3.org/WAI/WCAG22/Understanding/reflow.html
- https://www.w3.org/WAI/ARIA/apg/patterns/radio/
