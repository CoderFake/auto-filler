# UpPromote Affiliate Registration Auto-Filler — Design

## Purpose

A Windows desktop tool (PyQt6 GUI + Selenium) that takes one influencer's identity
(name + social links) and a list of UpPromote affiliate-registration URLs, then
opens one Chrome window with one tab per URL and auto-fills each registration
form. The user reviews and clicks Submit (and solves any captcha) manually in
the browser — the tool never submits or closes the browser itself.

Sample input this was designed against:

```
Stephanie Santana

https://www.instagram.com/glamzilla/
https://www.tiktok.com/@glamzilla
https://www.youtube.com/@GLAMZILLA
https://www.facebook.com/glamzilla
https://x.com/itsglamzilla
```

registered against `https://af.uppromote.com/lanyspace/register` (and, in
general, any other `af.uppromote.com/<brand>/register` page using the same
template).

## Confirmed reference form fields

Scraped from `af.uppromote.com/lanyspace/register` via Firecrawl:

| Person attribute | form `name` attr | Notes |
|---|---|---|
| `first_name` | `first_name` | required, plain text |
| `last_name` | `last_name` | required, plain text |
| `email` | `email` | required |
| `password` | `password` | required |
| `password` (again) | `password_confirmation` | required, same value |
| `website` | `website` | form shows a `https://` prefix; fallback for unmatched links |
| `instagram` | `instagram` | form shows `@` prefix; value = username only |
| `tiktok` | `tiktok` | form shows `@` prefix; value = username only |
| `facebook` | `facebook` | no prefix; value = full URL |
| `youtube` | `youtube` | form shows `https://youtube.com/` prefix; value = path after that, e.g. `@GLAMZILLA` |
| `twitter` | `twitter` | **disabled/hidden on this store** — must be skipped, not redirected elsewhere |

Also present but out of scope (disabled/hidden by default on this store, and
not part of the requested data): `company`, `vat_number`, `address`, `city`,
`zipcode`, `state`, `country`, `phone`, `personal_detail`, `w9_form`,
`payment_method` section.

Confirmed with the user:
- One person + N registration URLs per run; one shared email/password across
  all N forms.
- If a target field is disabled/hidden on a given store's form, skip it and
  log a warning — do not redirect its value to another field (e.g. an
  X/Twitter link is simply dropped if `twitter` is disabled, it is *not*
  pushed into `website`).
- Single Chrome window, one tab per URL (not one process per URL).
- Settings (email, password, urls text, user-info text) persist between runs
  via `QSettings`. Password is stored in plaintext in the OS-native settings
  store (Windows registry) — acceptable per user request, called out here as
  a known tradeoff.

## Architecture (MVC)

```
auto-fill/
  pyproject.toml                 # uv-managed deps: pyqt6, selenium
  src/autofill/
    main.py                      # entry point; builds MainWindow + AppController, runs QApplication
    models/
      person.py                  # Person dataclass (typed fields, one per fillable form field)
      parser.py                  # parse_user_info(text) -> Person; pure function, no Qt/Selenium
      settings_model.py          # QSettings wrapper: load/save email, password, urls_text, user_info_text
    views/
      main_window.py             # QWidget: inputs, textareas, Run button, log panel. No business logic.
    controllers/
      app_controller.py          # wires view signals -> parser + settings -> BrowserWorker; relays logs back
    automation/
      field_map.py                # FIELD_SPECS registry: Person attribute -> form `name` attribute
      browser_worker.py           # QThread: owns the Chrome driver; opens tabs; fills forms; never quits driver
  docs/superpowers/specs/         # this file
```

- **Model layer** (`models/`): `Person` is a plain `@dataclass`, one field per
  fillable attribute (`first_name`, `last_name`, `email`, `password`,
  `website`, `instagram`, `tiktok`, `facebook`, `twitter`, `youtube`), all
  defaulting to `""`. `parse_user_info()` and `Person` have zero Qt/Selenium
  imports, so they're trivially unit-testable. `SettingsModel` is the only
  model file allowed to import `PyQt6` (for `QSettings`), and it does nothing
  but load/save plain strings.
- **View layer** (`views/main_window.py`): layout and Qt signals only. Emits
  one signal, `run_requested(email, password, user_info_text, urls_text)`,
  and exposes slots to append a log line / enable-disable the Run button.
  Never imports `parser` or `browser_worker` directly.
- **Controller** (`controllers/app_controller.py`): the only module that
  imports from all three other layers. On `run_requested`: saves settings via
  `SettingsModel`, calls `parse_user_info()` to build a `Person`, fills in
  `person.email`/`person.password` from the credential fields, splits
  `urls_text` into a list, starts a `BrowserWorker` thread with
  `(person, urls)`, and connects the worker's `log`/`finished` signals to the
  view's log/Run-button slots.

## Scalability story: adding a new social platform later

This is the part the user specifically asked to keep easy. Adding support for
a new platform (say LinkedIn) requires exactly three one-line additions, no
branching logic anywhere:

1. **`models/person.py`** — add one field to the dataclass:
   ```python
   linkedin: str = ""
   ```
2. **`models/parser.py`** — add one entry to the `DOMAIN_RULES` registry
   (domain substring → which `Person` attribute to set → how to turn the raw
   URL into a stored value):
   ```python
   DomainRule("linkedin.com", "linkedin", extract_path_segment),
   ```
3. **`automation/field_map.py`** — add one entry to the `FIELD_SPECS`
   registry (which `Person` attribute → which form `name` attribute):
   ```python
   FieldSpec("linkedin", "linkedin"),
   ```

Neither `parser.parse_user_info()` nor `browser_worker.fill_form()` needs any
new `if`/`elif` branch — both just iterate their respective registry lists.

### `parser.py` structure

```python
@dataclass(frozen=True)
class DomainRule:
    domain_substr: str
    person_attr: str
    extract: Callable[[str], str]   # full URL -> value to store on Person

DOMAIN_RULES: list[DomainRule] = [
    DomainRule("instagram.com", "instagram", _strip_at_and_slashes),
    DomainRule("tiktok.com",    "tiktok",    _strip_at_and_slashes),
    DomainRule("facebook.com",  "facebook",  lambda url: url),
    DomainRule("youtube.com",   "youtube",   _path_after_domain),
    DomainRule("twitter.com",   "twitter",   lambda url: url),
    DomainRule("x.com",         "twitter",   lambda url: url),
]

def parse_user_info(text: str) -> Person: ...
```

Parsing algorithm:
1. Split input into non-empty, stripped lines.
2. The first line that is *not* a URL (no `://`) is the full name → split on
   the first whitespace into `first_name` / `last_name` (remainder, so
   multi-word last names survive).
3. For every remaining line, find the first matching `DomainRule` by
   substring match on the URL's netloc; call its `extract()` and set the
   corresponding `Person` attribute.
4. Any URL line matching no rule is treated as a generic homepage: set
   `website` (stripped of `https://`/`http://`) — but only if `website` isn't
   already set by an earlier line.

### `field_map.py` structure

```python
@dataclass(frozen=True)
class FieldSpec:
    person_attr: str        # attribute name on Person
    form_name: str          # value of the target <input>'s name="" attribute

FIELD_SPECS: list[FieldSpec] = [
    FieldSpec("first_name", "first_name"),
    FieldSpec("last_name",  "last_name"),
    FieldSpec("email",      "email"),
    FieldSpec("password",   "password"),
    FieldSpec("password",   "password_confirmation"),
    FieldSpec("website",    "website"),
    FieldSpec("instagram",  "instagram"),
    FieldSpec("tiktok",     "tiktok"),
    FieldSpec("facebook",   "facebook"),
    FieldSpec("twitter",    "twitter"),
    FieldSpec("youtube",    "youtube"),
]
```

## Automation (`automation/browser_worker.py`)

- `BrowserWorker(QThread)` takes a `Person` and a list of URLs.
- Builds one `webdriver.Chrome()` (Selenium 4 Selenium Manager resolves the
  driver binary automatically — no manual chromedriver download).
- For the first URL: navigate the initial tab. For each subsequent URL: open
  a new tab (`driver.switch_to.new_window('tab')`), then `driver.get(url)`.
- Per tab, `fill_form(driver, person)`:
  - `WebDriverWait` for the form container to appear.
  - For each `FieldSpec` in `FIELD_SPECS`: read `getattr(person, spec.person_attr)`;
    skip if empty. Try `driver.find_element(By.NAME, spec.form_name)`; if
    `NoSuchElementException`, or the element's `disabled` attribute is
    truthy, or `not element.is_displayed()`, skip and emit a `log` signal
    ("skipped twitter: disabled on this store"). Otherwise `clear()` +
    `send_keys(value)` and emit a `log` signal confirming the fill.
- Any exception while processing one URL (timeout, element churn, etc.) is
  caught, logged, and the worker moves on to the next URL — one bad tab never
  aborts the run.
- The driver is **never** `.quit()`-ed by the worker; all tabs stay open when
  the thread finishes so the user can review, solve captchas, and submit
  manually.
- Emits Qt signals: `log(str)` per event, `finished()` when all URLs are
  processed.

## GUI (`views/main_window.py`)

Single window, top to bottom:
1. Row: **Email** (`QLineEdit`) + **Password** (`QLineEdit`, `EchoMode.Password`) — shared across all URLs.
2. **User info** label + `QTextEdit` — paste name + social links block.
3. **Registration URLs (one per line)** label + `QTextEdit`.
4. **Run** `QPushButton` — disabled while a run is in progress, re-enabled on `finished`.
5. Read-only, auto-scrolling **Log** `QTextEdit` at the bottom — shows parsed
   `Person` summary, then per-tab/per-field fill status as the worker runs.

Validation before starting a run (in the controller, surfaced via the log
panel): email, password, user-info text, and urls text must all be non-empty;
otherwise show an error line in the log and don't start the worker.

## Persistence (`models/settings_model.py`)

Thin wrapper over `QSettings(org="AutoFill", app="UpPromoteFiller")` (or
similar) exposing `load() -> dict` / `save(email, password, urls_text,
user_info_text)`. `MainWindow` calls `load()` on startup to pre-fill widgets;
`AppController` calls `save()` right before starting a run.

## Packaging (not built in this pass, noted for later)

- Dependency/env management via `uv` (`pyproject.toml`).
- Later: `pyinstaller` to produce a Windows executable.
- Caveat to revisit then: Selenium Manager downloads the matching chromedriver
  at runtime, which needs internet access on first run on the target machine.
  If a fully offline exe is required later, bundle `chromedriver.exe`
  alongside instead.

## Testing

- Unit tests (`pytest`) for `parse_user_info()`, covering the exact sample
  from this spec: name split into `Stephanie`/`Santana`; instagram/tiktok
  username extraction; facebook kept as full URL; youtube path-after-domain
  extraction; twitter/x kept on `Person.twitter` but never redirected;
  generic-URL fallback into `website`.
- Manual/integration check: run the built app against the real
  `af.uppromote.com/lanyspace/register` page and confirm each visible field
  populates correctly and disabled fields (e.g. `twitter`) are skipped with a
  log line, not an exception.
