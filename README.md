Dieses Script nutzt die elabFTW API um Listen von Emailadressen zu erzeugen. Es können entweder die Adressen aller aktiven User (= User die sich schon einmal eingeloggt haben) oder die aller aktiven Team-Admins exportiert werden. Als Exportformate stehen bereit;: Textdatei (pro Zeile eine Adresse) für den Import in https://listserv.uni-muenster.de/mailman/admin/elab-info/members/sync oder einen Export für MS Outlook, bei dem die Adressen mit ` ; ` separiert sind.

Die Ausgabedateien landen im Ordner `output`.

Man benötigt einen API Key, den man unter https://elab-staging.uni-muenster.de/ucp.php?tab=4 bzw. https://elab.uni-muenster.de/ucp.php?tab=4 erzeugen kann. Er wird am Anfang abgefragt.

Ausgeführt kann das Script entweder lokal (Python muss installiert sein, bspw. mit [pyenv](https://github.com/pyenv/pyenv?tab=readme-ov-file#automatic-installer)) - dann ist `pipenv` zu empfehlen (das muss aber natürlich auch installiert sein). Oder eben über `docker compose` - dann muss das aber auch [installiert](https://docs.docker.com/engine/install/ubuntu/#install-using-the-repository) sein. 

## Pip

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python get_mails.py
deactivate
```

## Pipenv

```
pipenv install
pipenv run python get_mails.py
```

## Docker compose

```
docker compose run mailscript
```