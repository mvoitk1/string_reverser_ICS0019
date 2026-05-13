import csv
from pathlib import Path

from flask import Flask, jsonify, render_template, request


app = Flask(__name__)
app.json.ensure_ascii = False

DATA_FILE = Path(__file__).with_name("cafes.csv")


def parse_time(value):
    """Return minutes from midnight for HH:MM, H:MM, HH.MM or H.MM values."""
    if value is None:
        raise ValueError("Aeg puudub")

    normalized = str(value).strip().replace(".", ":")
    if ":" not in normalized:
        raise ValueError("Aeg peab olema kujul HH:MM")

    hour_text, minute_text = normalized.split(":", 1)
    if not hour_text.isdigit() or not minute_text.isdigit():
        raise ValueError("Aeg peab sisaldama ainult numbreid")

    hour = int(hour_text)
    minute = int(minute_text)
    if hour < 0 or hour > 23 or minute < 0 or minute > 59:
        raise ValueError("Aeg peab jääma vahemikku 00:00-23:59")

    return hour * 60 + minute


def normalize_time(value):
    minutes = parse_time(value)
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def load_cafes():
    cafes = []
    with DATA_FILE.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            cafes.append(
                {
                    "id": int(row["id"]),
                    "name": row["name"],
                    "location": row["location"],
                    "provider": row.get("provider", ""),
                    "time_open": normalize_time(row["time_open"]),
                    "time_closed": normalize_time(row["time_closed"]),
                }
            )
    return cafes


KOHVIKUD = load_cafes()


def next_id():
    if not KOHVIKUD:
        return 1
    return max(cafe["id"] for cafe in KOHVIKUD) + 1


def find_cafe(cafe_id):
    return next((cafe for cafe in KOHVIKUD if cafe["id"] == cafe_id), None)


def validate_cafe_data(data, require_all=True):
    errors = {}
    cleaned = {}

    fields = ["name", "location", "provider", "time_open", "time_closed"]
    for field in fields:
        value = data.get(field)
        if require_all and (value is None or str(value).strip() == ""):
            errors[field] = "Väli on kohustuslik"
        elif value is not None:
            cleaned[field] = str(value).strip()

    for field in ["time_open", "time_closed"]:
        if field in cleaned:
            try:
                cleaned[field] = normalize_time(cleaned[field])
            except ValueError as error:
                errors[field] = str(error)

    opening = cleaned.get("time_open")
    closing = cleaned.get("time_closed")
    if opening and closing and parse_time(opening) >= parse_time(closing):
        errors["time_closed"] = "Sulgemisaeg peab olema hilisem kui avamisaeg"

    return cleaned, errors


def filter_by_open_interval(cafes, start_time, end_time):
    start_minutes = parse_time(start_time)
    end_minutes = parse_time(end_time)
    if start_minutes >= end_minutes:
        raise ValueError("Algusaeg peab olema varasem kui lõpuaeg")

    return [
        cafe
        for cafe in cafes
        if parse_time(cafe["time_open"]) <= start_minutes
        and parse_time(cafe["time_closed"]) >= end_minutes
    ]


@app.route("/")
def index():
    return render_template("index.html")


@app.get("/api/kohvikud")
def get_cafes():
    return jsonify(KOHVIKUD)


@app.get("/api/kohvikud/open")
def get_cafes_by_opening_time():
    start_time = request.args.get("from") or request.args.get("time_open")
    end_time = request.args.get("to") or request.args.get("time_closed")

    if not start_time or not end_time:
        return (
            jsonify(
                {
                    "error": "Sisesta päringu parameetrid from ja to, näiteks /api/kohvikud/open?from=18:30&to=21:00"
                }
            ),
            400,
        )

    try:
        filtered = filter_by_open_interval(KOHVIKUD, start_time, end_time)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    return jsonify(filtered)


@app.post("/api/kohvikud")
def create_cafe():
    data = request.get_json(silent=True) or {}
    cleaned, errors = validate_cafe_data(data)
    if errors:
        return jsonify({"errors": errors}), 400

    cafe = {"id": next_id(), **cleaned}
    KOHVIKUD.append(cafe)
    return jsonify(cafe), 201


@app.put("/api/kohvikud/<int:cafe_id>")
def update_cafe(cafe_id):
    cafe = find_cafe(cafe_id)
    if cafe is None:
        return jsonify({"error": "Kohvikut ei leitud"}), 404

    data = request.get_json(silent=True) or {}
    cleaned, errors = validate_cafe_data(data, require_all=False)
    if errors:
        return jsonify({"errors": errors}), 400

    updated = {**cafe, **cleaned}
    if parse_time(updated["time_open"]) >= parse_time(updated["time_closed"]):
        return jsonify({"errors": {"time_closed": "Sulgemisaeg peab olema hilisem kui avamisaeg"}}), 400

    cafe.update(cleaned)
    return jsonify(cafe)


@app.delete("/api/kohvikud/<int:cafe_id>")
def delete_cafe(cafe_id):
    cafe = find_cafe(cafe_id)
    if cafe is None:
        return jsonify({"error": "Kohvikut ei leitud"}), 404

    KOHVIKUD.remove(cafe)
    return jsonify({"deleted": cafe})


if __name__ == "__main__":
    app.run(debug=True)
