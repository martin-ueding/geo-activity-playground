# Update and extend translations

This guide explains how to work with the internationalization (i18n) system in Geo Activity Playground. The project uses [Flask-Babel](https://python-babel.github.io/flask-babel/) for translations, which is based on the standard gettext workflow.

## Overview

<span v-pre>Translatable strings in templates are wrapped with `{{ _('...') }}` and in Python code with `_('...')`.</span> These strings are extracted into `.pot` (template) and `.po` (language-specific) files, then compiled into binary `.mo` files that Flask-Babel uses at runtime.

The translation files are located in:

```
src/geo_activity_playground/webui/translations/
├── messages.pot                    # Template with all extracted strings
└── de/                             # German translations
    └── LC_MESSAGES/
        ├── messages.po             # Human-editable translation file
        └── messages.mo             # Compiled binary (generated)
```

## Adding translatable strings

When adding new user-facing text, wrap it with the translation function:

**In Jinja2 templates:**

```jinja2
<h1>{{ _('My Page Title') }}</h1>
<p>{{ _('Welcome to the application!') }}</p>
```

**In Python code:**

```python
from flask_babel import gettext as _

flash(_('Activity saved successfully.'), 'success')
```

## Extracting new strings

After adding new translatable strings, extract them to update the `.pot` template:

```bash
uv run pybabel extract -F babel.cfg -o src/geo_activity_playground/webui/translations/messages.pot .
```

This scans all Python files and Jinja2 templates for `_()` calls and updates the template file.

## Updating existing translations

After extracting new strings, update all existing language catalogs:

```bash
uv run pybabel update --no-fuzzy-matching -i src/geo_activity_playground/webui/translations/messages.pot -d src/geo_activity_playground/webui/translations
```

This merges new strings into each language's `.po` file, marking them as untranslated (with empty `msgstr`).

## Adding a new language

To add support for a new language (e.g., French):

1. Initialize the language catalog:

    ```bash
    uv run pybabel init -i src/geo_activity_playground/webui/translations/messages.pot -d src/geo_activity_playground/webui/translations -l fr
    ```

2. Add the language code to the supported locales in `app.py`:

    ```python
    app.config["BABEL_SUPPORTED_LOCALES"] = ["en", "de", "fr"]
    ```

3. Edit the generated `.po` file at `src/geo_activity_playground/webui/translations/fr/LC_MESSAGES/messages.po` to add translations.

## Editing translations

The `.po` files are plain text and can be edited with any text editor. Each entry looks like:

```po
#: src/geo_activity_playground/webui/templates/page.html.j2:64
msgid "Activities"
msgstr "Aktivitäten"
```

- `#:` shows where the string is used (file and line number)
- `msgid` is the original English string
- `msgstr` is the translation (empty means untranslated)

For a better editing experience, consider using a dedicated PO editor like [Poedit](https://poedit.net/) or online platforms like [Weblate](https://weblate.org/) or [Transifex](https://www.transifex.com/).

## Compiling translations

The binary `.mo` files that Flask-Babel reads at runtime are not committed to
the repository — they're compiled automatically by a Hatchling build hook
(`hatch_build.py`) every time the project is built (`uv sync` or `uv build`).
After editing `.po` files, run:

```bash
uv sync --reinstall-package geo-activity-playground
```

to force a rebuild (a plain `uv sync` only reruns the hook when it detects
the project itself needs re-syncing). If you just want to check the compiled
output without a full rebuild, you can still compile manually:

```bash
uv run pybabel compile -d src/geo_activity_playground/webui/translations
```

## Testing translations

You can test translations by:

- Adding `?lang=de` (or another language code) to any URL
- Setting your browser's language preference
- The application respects the `Accept-Language` HTTP header

## Quick reference

| Task | Command |
|------|---------|
| Extract strings | `uv run pybabel extract -F babel.cfg -o src/geo_activity_playground/webui/translations/messages.pot .` |
| Update existing languages | `uv run pybabel update --no-fuzzy-matching -i src/geo_activity_playground/webui/translations/messages.pot -d src/geo_activity_playground/webui/translations` |
| Add new language | `uv run pybabel init -i src/geo_activity_playground/webui/translations/messages.pot -d src/geo_activity_playground/webui/translations -l LANG` |
| Compile translations | `uv run pybabel compile -d src/geo_activity_playground/webui/translations` |

## Typical workflow

When working on translations, the typical workflow is:

1. Add new `_()` wrapped strings in templates or Python code
2. Extract: `pybabel extract ...`
3. Update: `pybabel update ...`
4. Edit the `.po` files to add translations
5. Compile: `pybabel compile ...`
6. Test in the browser

