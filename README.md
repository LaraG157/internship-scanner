# internship-scanner

Helps me sort out future internship applications with necessary details.

Checks a list of careers pages once a week and opens a GitHub issue when one changes.

## Run it yourself

    python scanner.py

Needs Python 3.10 or newer, with no extra packages. The first run only records each page.

## Add an employer

Add a line to `pages.csv`: `Name,https://link-to-careers-page`

## Limits

- Any change to a page's text counts, including small or unimportant ones.
- Text that a page loads with JavaScript is not seen.
- Sites that disallow automated visits are skipped; check those by hand.
