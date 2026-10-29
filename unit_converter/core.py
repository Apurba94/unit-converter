"""Unit table (factor to SI base per dimension), temperature offsets and molar conversions."""
import re

# dimension -> {unit: factor to the dimension's base unit}
UNITS = {
    "mass": {"kg": 1.0, "g": 1e-3, "mg": 1e-6, "ug": 1e-9, "µg": 1e-9, "ng": 1e-12, "pg": 1e-15, "t": 1e3,
             "lb": 0.45359237, "oz": 0.028349523125, "Da": 1.66053906660e-27, "kDa": 1.66053906660e-24},
    "length": {"m": 1.0, "km": 1e3, "cm": 1e-2, "mm": 1e-3, "um": 1e-6, "µm": 1e-6, "nm": 1e-9, "pm": 1e-12,
               "A": 1e-10, "Å": 1e-10, "in": 0.0254, "ft": 0.3048, "yd": 0.9144, "mi": 1609.344},
    "volume": {"L": 1.0, "l": 1.0, "mL": 1e-3, "ml": 1e-3, "uL": 1e-6, "µL": 1e-6, "nL": 1e-9, "m3": 1e3,
               "cm3": 1e-3, "dL": 0.1, "gal": 3.785411784, "floz": 0.0295735295625},
    "time": {"s": 1.0, "ms": 1e-3, "us": 1e-6, "µs": 1e-6, "ns": 1e-9, "min": 60.0, "h": 3600.0,
             "d": 86400.0, "wk": 604800.0, "yr": 31557600.0},
    "amount": {"mol": 1.0, "mmol": 1e-3, "umol": 1e-6, "µmol": 1e-6, "nmol": 1e-9, "pmol": 1e-12},
    "concentration": {"M": 1.0, "mM": 1e-3, "uM": 1e-6, "µM": 1e-6, "nM": 1e-9, "pM": 1e-12,
                      "mol/L": 1.0, "mmol/L": 1e-3, "umol/L": 1e-6, "nmol/L": 1e-9},
    "mass_concentration": {"g/L": 1.0, "mg/L": 1e-3, "ug/L": 1e-6, "mg/mL": 1.0, "ug/mL": 1e-3, "ng/mL": 1e-6,
                           "mg/dL": 1e-2, "g/dL": 10.0, "ppm": 1e-3, "kg/m3": 1.0},
    "pressure": {"Pa": 1.0, "kPa": 1e3, "MPa": 1e6, "bar": 1e5, "mbar": 100.0, "atm": 101325.0,
                 "mmHg": 133.322387415, "torr": 133.322368421, "psi": 6894.757293168},
    "energy": {"J": 1.0, "kJ": 1e3, "MJ": 1e6, "cal": 4.184, "kcal": 4184.0, "eV": 1.602176634e-19,
               "Wh": 3600.0, "kWh": 3.6e6},
    "area": {"m2": 1.0, "cm2": 1e-4, "mm2": 1e-6, "km2": 1e6, "ha": 1e4, "acre": 4046.8564224, "ft2": 0.09290304},
    "speed": {"m/s": 1.0, "km/h": 1 / 3.6, "mph": 0.44704, "knot": 0.514444444},
    "frequency": {"Hz": 1.0, "kHz": 1e3, "MHz": 1e6, "GHz": 1e9, "rpm": 1 / 60.0},
    "data": {"B": 1.0, "kB": 1e3, "MB": 1e6, "GB": 1e9, "TB": 1e12, "KiB": 1024.0, "MiB": 1024.0 ** 2,
             "GiB": 1024.0 ** 3, "TiB": 1024.0 ** 4},
}
TEMPERATURE = {"K", "C", "°C", "degC", "F", "°F", "degF"}
_LOOKUP = {}
for _dim, _table in UNITS.items():
    for _u in _table:
        _LOOKUP.setdefault(_u, []).append(_dim)


def dimension_of(unit):
    if unit in TEMPERATURE:
        return "temperature"
    dims = _LOOKUP.get(unit)
    if not dims:
        raise ValueError("unknown unit %r" % unit)
    return dims[0]


def _to_kelvin(v, u):
    u = u.replace("°", "").replace("deg", "")
    return v if u == "K" else v + 273.15 if u == "C" else (v - 32) * 5 / 9 + 273.15


def _from_kelvin(k, u):
    u = u.replace("°", "").replace("deg", "")
    return k if u == "K" else k - 273.15 if u == "C" else (k - 273.15) * 9 / 5 + 32


def convert(value, from_unit, to_unit, molar_mass=None):
    """Convert value between units. molar_mass (g/mol) enables mass <-> amount and
    molar <-> mass concentration conversions."""
    if from_unit == to_unit:
        return value
    if from_unit in TEMPERATURE or to_unit in TEMPERATURE:
        if not (from_unit in TEMPERATURE and to_unit in TEMPERATURE):
            raise ValueError("cannot convert %s to %s" % (from_unit, to_unit))
        return _from_kelvin(_to_kelvin(value, from_unit), to_unit)
    d1, d2 = dimension_of(from_unit), dimension_of(to_unit)
    for d in _LOOKUP.get(from_unit, []):
        if to_unit in UNITS[d]:
            return value * UNITS[d][from_unit] / UNITS[d][to_unit]
    if molar_mass:
        base = value * UNITS[d1][from_unit]
        pair = (d1, d2)
        if pair == ("mass", "amount"):          # kg -> mol
            return base * 1000 / molar_mass / UNITS[d2][to_unit]
        if pair == ("amount", "mass"):
            return base * molar_mass / 1000 / UNITS[d2][to_unit]
        if pair == ("concentration", "mass_concentration"):   # mol/L -> g/L
            return base * molar_mass / UNITS[d2][to_unit]
        if pair == ("mass_concentration", "concentration"):
            return base / molar_mass / UNITS[d2][to_unit]
    raise ValueError("cannot convert %s (%s) to %s (%s)%s" % (from_unit, d1, to_unit, d2,
                     "" if molar_mass else "; a molar mass may be required"))


_Q = re.compile(r"^\s*([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)\s*([^\d\s].*?)?\s*$")


def parse_quantity(text):
    """'5.2 mg' -> (5.2, 'mg'); '37 °C' -> (37.0, '°C'); '12' -> (12.0, None)."""
    m = _Q.match(text)
    if not m:
        raise ValueError("cannot parse quantity %r" % text)
    return float(m.group(1)), (m.group(2) or None)


def convert_column(rows, col, from_unit, to_unit, molar_mass=None, digits=None, new_name=None):
    """Convert a column of row dicts in place-like fashion; returns (new_rows, failures)."""
    out, failures = [], 0
    target = new_name or col
    for r in rows:
        r = dict(r)
        raw = (r.get(col) or "").strip()
        try:
            v, u = parse_quantity(raw)
            res = convert(v, u or from_unit, to_unit, molar_mass)
            r[target] = repr(round(res, digits)) if digits is not None else repr(res)
        except ValueError:
            failures += bool(raw)
            r[target] = raw if target == col else ""
        out.append(r)
    return out, failures
