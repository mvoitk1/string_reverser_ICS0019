# TalTechi söögikohtade Flaski rakendus

See projekt on Python Flaskiga tehtud kodutöö, mis sisaldab TalTechi piirkonna söögikohtade andmestikku, JSON API-t ja veebilehte nende andmete kasutamiseks.

Rakenduses saab:

- vaadata kõiki söögikohti;
- otsida söögikohti ajavahemiku järgi, kus söögikoht peab kogu sisestatud aja avatud olema;
- lisada uue söögikoha;
- muuta olemasoleva söögikoha andmeid;
- kustutada söögikoha.

Algandmed asuvad failis `cafes.csv`. Fail on UTF-8 kodeeringus, et täpitähed oleksid korrektselt näha.

## Käivitamine

Mine terminalis projekti kausta:

```bash
cd /Users/madisvoitk/dev/School/PycharmProjects/ics0019web
```

Käivita Flaski rakendus:

```bash
.venv/bin/python app.py
```

Seejärel ava brauseris:

```text
http://127.0.0.1:5000
```

Kui port `5000` on juba kasutuses, saab rakenduse käivitada näiteks pordil `5001`:

```bash
.venv/bin/python -c 'from app import app; app.run(host="127.0.0.1", port=5001, debug=False)'
```

Siis ava brauseris:

```text
http://127.0.0.1:5001
```

## Rakenduse kinnipanek

Kui rakendus töötab terminalis, vajuta samas terminaliaknas:

```text
Ctrl + C
```

Kui rakendus käivitati PyCharmis, vajuta PyCharmi Run aknas punast Stop nuppu.

## API otspunktid

Kõigi kohvikute pärimine:

```http
GET /api/kohvikud
```

Avamisaja järgi pärimine:

```http
GET /api/kohvikud/open?from=18:30&to=21:00
```

Näiteks päring `18:30-21:00` tagastab ainult need söögikohad, mis on kogu selle aja jooksul avatud.

Uue kohviku lisamine:

```http
POST /api/kohvikud
```

Näidis JSON:

```json
{
  "name": "Uus Kohvik",
  "location": "Akadeemia tee 1",
  "provider": "Teenusepakkuja OÜ",
  "time_open": "09:00",
  "time_closed": "17:00"
}
```

Kohviku muutmine:

```http
PUT /api/kohvikud/1
```

Kohviku kustutamine:

```http
DELETE /api/kohvikud/1
```

## Failid

- `app.py` - Flaski rakendus, API ja andmete valideerimine.
- `cafes.csv` - algne söögikohtade andmestik.
- `templates/index.html` - veebilehe HTML.
- `static/app.js` - veebilehe JavaScript API päringute tegemiseks.
- `static/styles.css` - veebilehe kujundus.

## Märkus andmete kohta

Lisamine, muutmine ja kustutamine toimub rakenduse mälus. Kui Flaski rakendus sulgeda ja uuesti käivitada, loetakse algandmed uuesti failist `cafes.csv`.
