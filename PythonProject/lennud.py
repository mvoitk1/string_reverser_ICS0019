from pathlib import Path
import argparse

import cartopy.crs as ccrs
import cartopy.feature as cfeature
import cartopy
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D


DEFAULT_AUTHOR_NAME = "Madis Voitk"
BASE_DIR = Path(__file__).resolve().parent
AIRPORTS_FILE = BASE_DIR / "airports.csv"
FLIGHTS_2020_FILE = BASE_DIR / "otselennud20.csv"
FLIGHTS_2026_FILE = BASE_DIR / "otselennud26.csv"
OUTPUT_FILE = BASE_DIR / "lennud.png"
MAP_DATA_DIR = BASE_DIR / ".cartopy"
ORIGIN_IATA = "TLL"


def load_airports() -> pd.DataFrame:
    airports = pd.read_csv(AIRPORTS_FILE, usecols=["IATA", "Latitude", "Longitude"])
    airports = airports.dropna(subset=["IATA", "Latitude", "Longitude"]).copy()
    airports["IATA"] = airports["IATA"].astype(str).str.strip().str.upper()
    return airports.drop_duplicates(subset="IATA", keep="first")


def load_flights(file_path: Path) -> pd.DataFrame:
    flights = pd.read_csv(file_path, sep=";")
    flights["IATA"] = flights["IATA"].astype(str).str.strip().str.upper()
    return flights


def merge_with_airports(flights: pd.DataFrame, airports: pd.DataFrame, year: str) -> pd.DataFrame:
    merged = flights.merge(airports, on="IATA", how="left", validate="many_to_one")
    missing = merged[merged["Latitude"].isna() | merged["Longitude"].isna()]["IATA"].tolist()
    if missing:
        raise ValueError(f"Coordinates missing for {year}: {', '.join(sorted(set(missing)))}")
    return merged


def draw_routes(ax, origin_lon: float, origin_lat: float, flights: pd.DataFrame, color: str, label: str) -> None:
    for _, row in flights.iterrows():
        ax.plot(
            [origin_lon, row["Longitude"]],
            [origin_lat, row["Latitude"]],
            color=color,
            linewidth=1.8,
            alpha=0.85,
            transform=ccrs.Geodetic(),
            zorder=2,
        )

    ax.scatter(
        flights["Longitude"],
        flights["Latitude"],
        color=color,
        s=34,
        transform=ccrs.PlateCarree(),
        zorder=3,
        label=label,
    )

    for _, row in flights.iterrows():
        ax.text(
            row["Longitude"] + 0.4,
            row["Latitude"] + 0.25,
            row["IATA"],
            fontsize=8,
            color=color,
            transform=ccrs.PlateCarree(),
            zorder=4,
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Visualize direct flights from Tallinn airport.")
    parser.add_argument(
        "--name",
        default=DEFAULT_AUTHOR_NAME,
        help="Author name shown in the map title.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    MAP_DATA_DIR.mkdir(exist_ok=True)
    cartopy.config["data_dir"] = str(MAP_DATA_DIR)

    airports = load_airports()
    flights_2020 = merge_with_airports(load_flights(FLIGHTS_2020_FILE), airports, "2020")
    flights_2026 = merge_with_airports(load_flights(FLIGHTS_2026_FILE), airports, "2026")

    origin = airports.loc[airports["IATA"] == ORIGIN_IATA]
    if origin.empty:
        raise ValueError(f"Origin airport {ORIGIN_IATA} not found in airports.csv")

    origin_lat = float(origin.iloc[0]["Latitude"])
    origin_lon = float(origin.iloc[0]["Longitude"])

    destinations_2020 = flights_2020.loc[flights_2020["IATA"] != ORIGIN_IATA].copy()
    destinations_2026 = flights_2026.loc[flights_2026["IATA"] != ORIGIN_IATA].copy()

    projection = ccrs.LambertConformal(central_longitude=15, central_latitude=54)
    fig = plt.figure(figsize=(14, 11))
    ax = plt.axes(projection=projection)
    ax.set_extent([-20, 50, 25, 72], crs=ccrs.PlateCarree())

    ax.add_feature(cfeature.LAND, facecolor="#f4f1e8")
    ax.add_feature(cfeature.OCEAN, facecolor="#dcecf8")
    ax.add_feature(cfeature.COASTLINE, linewidth=0.7)
    ax.add_feature(cfeature.BORDERS, linewidth=0.5, linestyle=":")
    ax.gridlines(draw_labels=False, linewidth=0.35, color="gray", alpha=0.45, linestyle="--")

    ax.scatter(
        origin_lon,
        origin_lat,
        color="black",
        s=65,
        marker="*",
        transform=ccrs.PlateCarree(),
        zorder=5,
    )
    ax.text(
        origin_lon + 0.5,
        origin_lat + 0.35,
        ORIGIN_IATA,
        fontsize=9,
        fontweight="bold",
        transform=ccrs.PlateCarree(),
        zorder=6,
    )

    draw_routes(ax, origin_lon, origin_lat, destinations_2020, color="red", label="2020")
    draw_routes(ax, origin_lon, origin_lat, destinations_2026, color="green", label="2026")

    legend_handles = [
        Line2D([0], [0], marker="*", color="black", linestyle="None", markersize=10, label="Tallinn (TLL)"),
        Line2D([0], [0], color="red", marker="o", linewidth=1.8, markersize=6, label="2020"),
        Line2D([0], [0], color="green", marker="o", linewidth=1.8, markersize=6, label="2026"),
    ]
    ax.legend(handles=legend_handles, loc="lower left")
    ax.set_title(f"Tallinna Lennujaama lennud 2020 ja 2026, {args.name}", fontsize=16, pad=14)

    plt.savefig(OUTPUT_FILE, dpi=300, bbox_inches="tight")
    plt.show()


if __name__ == "__main__":
    main()
