import json
import pandas as pd

COLUMNS = ["date", "state", "district", "water_supplied_mld", "water_consumed_mld"]

def load_config(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def find_district(name, state, config):
    key = " ".join(str(name).strip().casefold().split())
    if not key:
        return None
    for alias, pair in config.get("aliases", {}).items():
        if key == alias.casefold():
            return tuple(pair) if pair[0] == state else None
    compact = lambda s: "".join(c for c in s.casefold() if c.isalnum())
    for district in config["states"].get(state, []):
        if key == district.casefold() or compact(key) == compact(district):
            return state, district
    return None

def validate_data(df):
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))
    out = df[COLUMNS].copy()
    out["date"] = pd.to_datetime(out["date"], errors="coerce")
    if out["date"].isna().any():
        raise ValueError("Invalid date found. Use YYYY-MM-DD.")
    for col in ["water_supplied_mld", "water_consumed_mld"]:
        out[col] = pd.to_numeric(out[col], errors="coerce")
        if out[col].isna().any() or (out[col] < 0).any():
            raise ValueError(f"{col} must contain non-negative numbers.")
    out["state"] = out["state"].astype(str).str.strip()
    out["district"] = out["district"].astype(str).str.strip()
    return out.groupby(["date","state","district"], as_index=False)[
        ["water_supplied_mld","water_consumed_mld"]
    ].mean().sort_values("date")

def summarize(df):
    supply = float(df.water_supplied_mld.mean())
    use = float(df.water_consumed_mld.mean())
    return {
        "supply": supply, "consumed": use, "gap": supply-use,
        "utilization": (use/supply*100 if supply else 0)
    }
