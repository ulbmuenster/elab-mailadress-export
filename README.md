# elab-mailadress-export

CLI-Tool zum Export von E-Mail-Adressen aus ElabFTW für Mailinglisten.

Exportiert Adressen aller aktiven Nutzer, aller Team-Admins oder aller Mitglieder eines bestimmten Teams. Unterstützt Staging (`elab-staging.uni-muenster.de`) und Produktion (`elab.uni-muenster.de`).

Ausgabedateien landen im Ordner `output/`.

## Download (Windows)

Unter [Releases](../../releases) steht eine fertige `get_mails.exe` bereit — kein Python nötig.

Nach dem Download starten:

```
get_mails.exe
```

API-Key unter https://elab.uni-muenster.de/ucp.php?tab=4 erzeugen.

## Ausgabeformate

- **Textdatei** (eine Adresse pro Zeile) — für Import in [Mailman](https://listserv.uni-muenster.de/mailman/admin/elab-info/members/sync)
- **Outlook** (Adressen mit ` ; ` getrennt) — direkt ins An-Feld einfügen

## Lokale Ausführung (Entwicklung)

### uv (empfohlen)

```bash
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
python get_mails.py
```

### pip

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python get_mails.py
```

### Pipenv

```bash
pipenv install
pipenv run python get_mails.py
```

### Docker Compose

```bash
docker compose run mailscript
```

## Lizenz

MIT
