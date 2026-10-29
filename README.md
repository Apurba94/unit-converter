# unit-converter

**Convert scientific units reliably, one value or whole CSV columns at a time: mass, volume,
concentration (molar and mass, with molar mass), pressure, energy, temperature and more.**

Part of the *Research Automation Toolkit*: 100 open tools for daily research work.

## Why

Merging data from different labs, instruments or countries means converting mg/dL to mmol/L,
°F to °C, psi to kPa, inches to cm. Doing it in spreadsheets with hand-typed factors is a common
source of silent, order-of-magnitude errors. A tested conversion table used from scripts removes that risk.

## Features

- 13 dimensions, 140+ units, including micro-sign and ASCII variants (`µg`/`ug`)
- Temperature with offsets (K, °C, °F)
- Molar mass bridges: g <-> mol, mM <-> mg/L, mg/dL <-> mmol/L (e.g. glucose, cholesterol)
- Quantity parsing (`"5.2 mg"`, `"37°C"`); per-cell units in CSV override `--from`
- CSV mode: convert several columns, optionally into new columns, rounding, failure count

## Usage

```bash
pip install .
unit-converter "98.6 F" --to C
unit-converter "5.5 mg/dL" --to mM --mw 180.16          # glucose
unit-converter --csv labs.csv -c weight --from lb --to kg --suffix _kg -d 2 -o labs_si.csv
unit-converter --list
```

## Testing

```bash
python -m unittest discover -s tests -t .
```

## License

MIT (c) JANIN A APURBA
