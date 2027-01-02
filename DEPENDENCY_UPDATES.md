# Dependency Updates

Renovate öffnet **einen PR** (`renovate/all`) für alle Deps. Wir arbeiten auf diesem Branch, nicht direkt auf `main`.

## Workflow

Die **Version** wird immer im **letzten, eigenen Commit** gebumpt.
Davor: erst die Deps, dann ggf. spaCy.

**1. Commit: alle Deps außer spaCy + Fixes**
- Alle anstehenden Dep-Updates außer spaCy anwenden.
- Offene Security-PRs von Renovate mit aufnehmen (sie kommen einzeln, z. B. für `certifi`). Renovate schließt sie nach dem Merge selbst.
- Transitive Deps aktualisiert Renovate sonst nicht, daher das Lockfile von Hand nachziehen. Die Grenze von 3 Tagen entspricht `minimumReleaseAge`; der zweite Aufruf nimmt sie wieder aus dem Lockfile, die Versionen bleiben (braucht ein aktuelles uv):
  ```shell
  uvx uv@latest lock --upgrade --exclude-newer "3 days"
  uvx uv@latest lock
  ```
  Ist ein Security-Fix jünger als 3 Tage, das Paket beim ersten Aufruf ausnehmen, sonst fällt es auf die alte Version zurück: `--exclude-newer-package <paket>=false`. Danach im Lockfile prüfen, dass die Security-Fixes noch drin sind.
- spaCy auf der **alten** Version belassen (den spaCy-Bump aus dem PR zurücknehmen).
- `uv sync`, dann das Sprachmodell ziehen: `uv run python -m spacy download de_core_news_sm`.
- `uv run ruff check . && uv run mypy . && uv run pytest` müssen grün sein; nötige Fixes gehören in diesen Commit.

**2. Ist spaCy dabei?**
Auch im [Dependency Dashboard](https://github.com/mia-gmbh/fun-sentence-splitter/issues/8) nachsehen: Ein Update kann dort anstehen, ohne im PR zu stecken.
Falls ja, `./evaluate.sh .data` ausführen. Es zieht automatisch die neueste spaCy-Version und vergleicht sie mit der aktuell gesetzten (noch alten).
- gut genug → **Commit: spaCy updaten** (spaCy-Abhängigkeit auf die neue Version)
- nicht gut genug / nicht dabei → spaCy weglassen, **kein Commit**

*Getestet wird sm/md/lg. Auf ein größeres Modell nur wechseln, wenn neue spaCy-Version + größeres Modell ≥10% besser sind; sonst diskutieren (größere Modelle sind deutlich langsamer). Läuft im uv-Venv (Skript nutzt `uv run`/`uv pip`, nichts global).*

**3. Commit: Version setzen** (`pyproject.toml`: `version`)
- Format: `0.<minor>.<spaCy-ohne-Punkte>.<Datum>`, z. B. spaCy `3.8.14` am 24.07.2026 → `0.4.3814.20260724`.
- `<minor>` anheben statt nur Datum: bei signifikanten Änderungen oder bei einem zweiten Release am selben Tag.
- Danach `uv lock`, damit die Version auch im Lockfile steht.

## Gut zu wissen

- Sobald wir auf den Branch gepusht haben, fasst Renovate ihn nicht mehr an. Die Rebase-Checkbox im PR nicht anhaken: Sie verwirft unsere Commits.
- Der Merge einer neuen Version **veröffentlicht auf PyPI** und lässt sich nicht zurücknehmen. `publish.yml` lädt genau das Paket hoch, das der Build auf `main` gebaut und getestet hat, und nur wenn dieser Build grün ist.
- Ohne neue Version wird nichts veröffentlicht.
- Veröffentlicht wird über das GitHub-Environment `pypi`, das nur `main` zulässt. Der Trusted Publisher bei PyPI muss dasselbe Environment eingetragen haben, sonst schützt es nicht.
