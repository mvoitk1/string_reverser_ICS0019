# Tallinna Lennujaama Otselennud

See projekt visualiseerib Tallinna lennujaama otselennud Euroopa kaardil kahel ajahetkel:

- `2020` ehk COVID-eelne periood
- `2026` ehk praegune lennuvõrk

Kaart joonistatakse `cartopy` ja `matplotlib` abil ning andmed loetakse `pandas` teegiga CSV-failidest.

## Failid

- `lennud.py` - põhiprogramm, mis loeb andmed ja joonistab kaardi
- `airports.csv` - lennujaamade andmebaas koos IATA koodide ja koordinaatidega
- `otselennud20.csv` - Tallinna otselennud 2020. aastal
- `otselennud26.csv` - Tallinna otselennud 2026. aastal
- `requirements.txt` - vajalikud Pythoni teegid
- `lennud.png` - programmi väljundpilt

## Nõuded

Projekt vajab Pythonit ja järgmisi teeke:

- `pandas`
- `matplotlib`
- `cartopy`

Paigaldamine:

```bash
python3 -m pip install -r requirements.txt
```

Või kui kasutad projekti virtuaalkeskkonda:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## Käivitamine

Vaikimisi kasutatakse pealkirjas nime `Madis Voitk`.

```bash
python lennud.py
```

Kui soovid oma nime pealkirjas muuta:

```bash
python lennud.py --name "Madis Voitk"
```

## Tulemus

Programm:

- loeb kõik kolm CSV-faili `pandas` abil
- seob otselendude failid `airports.csv` failiga `IATA` koodi järgi
- joonistab Euroopa kaardi
- märgib Tallinna (`TLL`) lähtepunktina
- joonistab geodeetilised lennuliinid:
  - punane `2020`
  - roheline `2026`
- lisab sihtkohtade `IATA` sildid
- lisab pealkirja ja legendi
- salvestab tulemuse faili `lennud.png`

## Märkused

- Esimesel käivitamisel võib `cartopy` laadida alla kaardi alusandmed.
- Kui töötad graafilises keskkonnas, kuvatakse kaart lisaks salvestamisele ka ekraanil.
