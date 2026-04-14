"""
app.py – Flask Web Application for Train Trip Management
DSS University Project – Part 2

Technical constraints honoured:
  - xml.dom.minidom  → used for "search by trip code" (full DOM traversal)
  - xml.etree.ElementTree → used for statistics (cheapest/priciest per line,
                            count of trips per train type)
  - Flask            → web framework

Run:
    pip install flask
    python app.py
Then open: http://127.0.0.1:5000
"""

from flask import Flask, render_template, request
import xml.dom.minidom as minidom          # DOM API  – required for search by code
import xml.etree.ElementTree as ET        # ElementTree API – required for statistics

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
app = Flask(__name__)
XML_FILE = "transport.xml"   # must sit in the same directory as app.py


# ===========================================================================
# HELPER – STATION LOOKUP TABLE
# ===========================================================================
def build_station_map(root):
    """
    Build a dict { station_id : station_name } from the <stations> element.
    Works with either an ElementTree Element or a minidom Document.
    We keep a separate version for each API below.
    """
    mapping = {}
    for station in root.findall(".//station"):
        mapping[station.get("id")] = station.get("name")
    return mapping


# ===========================================================================
# PART A – DOM (minidom) helpers
# Used ONLY in the "search by trip code" route, as required.
# ===========================================================================

def load_dom():
    """Parse transport.xml with minidom and return the Document object."""
    return minidom.parse(XML_FILE)


def get_attr(element, attr):
    """Safe helper to read an attribute from a minidom Element."""
    return element.getAttribute(attr) if element.hasAttribute(attr) else ""


def dom_station_map(doc):
    """Build station id→name dict from a minidom Document."""
    mapping = {}
    for s in doc.getElementsByTagName("station"):
        mapping[get_attr(s, "id")] = get_attr(s, "name")
    return mapping


def dom_find_trip(doc, code):
    """
    Search for a <trip code='XXX'> element using DOM traversal.
    Returns a dict with all trip details, or None if not found.
    """
    stations = dom_station_map(doc)

    for trip_el in doc.getElementsByTagName("trip"):
        if get_attr(trip_el, "code") == code:

            # Walk up the DOM to find the parent <line> element
            # trip → trips → line
            line_el = trip_el.parentNode.parentNode

            dep_id   = get_attr(line_el, "departure")
            arr_id   = get_attr(line_el, "arrival")
            line_code = get_attr(line_el, "code")

            # Collect <schedule> child
            sched_el = trip_el.getElementsByTagName("schedule")[0]

            # Collect all <class> children
            classes = []
            for cls_el in trip_el.getElementsByTagName("class"):
                classes.append({
                    "type":  get_attr(cls_el, "type"),
                    "price": get_attr(cls_el, "price"),
                })

            # <days> text content
            days_els = trip_el.getElementsByTagName("days")
            days_text = days_els[0].firstChild.nodeValue.strip() if days_els else "—"

            return {
                "code":       code,
                "line":       line_code,
                "departure":  stations.get(dep_id,  dep_id),
                "arrival":    stations.get(arr_id,  arr_id),
                "dep_time":   get_attr(sched_el, "departure"),
                "arr_time":   get_attr(sched_el, "arrival"),
                "train_type": get_attr(trip_el, "type"),
                "classes":    classes,
                "days":       days_text,
            }
    return None   # trip code not found


# ===========================================================================
# PART B – ElementTree helpers
# Used for statistics and all filter queries, as required.
# ===========================================================================

def load_et():
    """Parse transport.xml with ElementTree and return the root Element."""
    return ET.parse(XML_FILE).getroot()


def et_build_trips(root):
    """
    Build a flat list of trip dicts from the ElementTree root.
    Each dict contains all fields needed for filtering and display.
    """
    stations = build_station_map(root)
    trips = []

    for line in root.findall(".//line"):
        dep_id    = line.get("departure")
        arr_id    = line.get("arrival")
        line_code = line.get("code")

        for trip in line.findall(".//trip"):
            sched = trip.find("schedule")
            days_el = trip.find("days")

            # Prices: gather all <class> prices as integers for comparison
            classes = []
            prices  = []
            for cls in trip.findall("class"):
                price_val = int(cls.get("price", 0))
                classes.append({
                    "type":  cls.get("type"),
                    "price": price_val,
                })
                prices.append(price_val)

            trips.append({
                "code":       trip.get("code"),
                "line":       line_code,
                "departure":  stations.get(dep_id,  dep_id),
                "arrival":    stations.get(arr_id,  arr_id),
                "dep_time":   sched.get("departure") if sched is not None else "—",
                "arr_time":   sched.get("arrival")   if sched is not None else "—",
                "train_type": trip.get("type"),
                "classes":    classes,
                "min_price":  min(prices) if prices else 0,
                "max_price":  max(prices) if prices else 0,
                "days":       days_el.text.strip() if days_el is not None else "—",
            })
    return trips


# ===========================================================================
# STATISTICS – computed with ElementTree (required)
# ===========================================================================

def compute_statistics():
    """
    Uses ElementTree to compute:
      1. For each line: cheapest and most expensive trip (by min_price).
      2. Count of trips per train type across all lines.
    Returns (line_stats, type_counts).
    """
    root     = load_et()
    stations = build_station_map(root)
    all_trips = et_build_trips(root)

    # --- Per-line stats ---
    line_stats = {}
    for line in root.findall(".//line"):
        line_code = line.get("code")
        dep_name  = stations.get(line.get("departure"), "?")
        arr_name  = stations.get(line.get("arrival"),   "?")

        line_trips = [t for t in all_trips if t["line"] == line_code]
        if not line_trips:
            continue

        cheapest   = min(line_trips, key=lambda t: t["min_price"])
        priciest   = max(line_trips, key=lambda t: t["max_price"])

        line_stats[line_code] = {
            "route":     f"{dep_name} → {arr_name}",
            "cheapest":  cheapest,
            "priciest":  priciest,
            "num_trips": len(line_trips),
        }

    # --- Trips per train type ---
    type_counts = {}
    for trip in all_trips:
        t = trip["train_type"]
        type_counts[t] = type_counts.get(t, 0) + 1

    return line_stats, type_counts


# ===========================================================================
# FLASK ROUTES
# ===========================================================================

@app.route("/")
def index():
    """
    Home page: shows all search/filter forms.
    Pre-populates city and train-type dropdowns from the XML data.
    """
    root   = load_et()
    trips  = et_build_trips(root)

    # Unique departure/arrival cities for dropdown menus
    departures = sorted({t["departure"] for t in trips})
    arrivals   = sorted({t["arrival"]   for t in trips})
    types      = sorted({t["train_type"] for t in trips})

    return render_template("index.html",
                           departures=departures,
                           arrivals=arrivals,
                           types=types)


# ---------------------------------------------------------------------------
# Route 1 – Search by trip code  (uses DOM / minidom)
# ---------------------------------------------------------------------------
@app.route("/search_code", methods=["GET", "POST"])
def search_code():
    """
    Accepts a trip code (e.g. T101) and returns full details
    fetched via the DOM API (xml.dom.minidom), as required.
    """
    trip   = None
    error  = None
    code   = ""

    if request.method == "POST":
        code = request.form.get("code", "").strip().upper()
        if code:
            doc  = load_dom()          # DOM parse
            trip = dom_find_trip(doc, code)
            if trip is None:
                error = f"No trip found with code '{code}'."
        else:
            error = "Please enter a trip code."

    return render_template("search_code.html",
                           trip=trip,
                           error=error,
                           code=code)


# ---------------------------------------------------------------------------
# Route 2 – Filter by departure and arrival cities  (uses ElementTree)
# ---------------------------------------------------------------------------
@app.route("/filter_cities", methods=["GET", "POST"])
def filter_cities():
    """
    Filters trips by departure city, arrival city, or both.
    Uses ElementTree for parsing and filtering.
    """
    root  = load_et()
    trips = et_build_trips(root)

    departures = sorted({t["departure"] for t in trips})
    arrivals   = sorted({t["arrival"]   for t in trips})

    results    = []
    dep_sel    = ""
    arr_sel    = ""

    if request.method == "POST":
        dep_sel = request.form.get("departure", "").strip()
        arr_sel = request.form.get("arrival",   "").strip()

        results = trips  # start with all
        if dep_sel:
            results = [t for t in results if t["departure"] == dep_sel]
        if arr_sel:
            results = [t for t in results if t["arrival"]   == arr_sel]

    return render_template("filter_cities.html",
                           results=results,
                           departures=departures,
                           arrivals=arrivals,
                           dep_sel=dep_sel,
                           arr_sel=arr_sel)


# ---------------------------------------------------------------------------
# Route 3 – Filter by train type  (uses ElementTree)
# ---------------------------------------------------------------------------
@app.route("/filter_type", methods=["GET", "POST"])
def filter_type():
    """
    Filters trips by train type (Normal, Rapid, Coradia, Express).
    Uses ElementTree for parsing and filtering.
    """
    root  = load_et()
    trips = et_build_trips(root)
    types = sorted({t["train_type"] for t in trips})

    results   = []
    type_sel  = ""

    if request.method == "POST":
        type_sel = request.form.get("train_type", "").strip()
        if type_sel:
            results = [t for t in trips if t["train_type"] == type_sel]

    return render_template("filter_type.html",
                           results=results,
                           types=types,
                           type_sel=type_sel)


# ---------------------------------------------------------------------------
# Route 4 – Filter by maximum price  (uses ElementTree)
# ---------------------------------------------------------------------------
@app.route("/filter_price", methods=["GET", "POST"])
def filter_price():
    """
    Shows all trips whose MINIMUM price (cheapest class) is ≤ user's budget.
    Uses ElementTree for parsing and filtering.
    """
    root    = load_et()
    trips   = et_build_trips(root)

    results   = []
    max_price = ""
    error     = None

    if request.method == "POST":
        raw = request.form.get("max_price", "").strip()
        try:
            max_price = int(raw)
            results   = [t for t in trips if t["min_price"] <= max_price]
            results   = sorted(results, key=lambda t: t["min_price"])
        except ValueError:
            error = "Please enter a valid integer price."

    return render_template("filter_price.html",
                           results=results,
                           max_price=max_price,
                           error=error)


# ---------------------------------------------------------------------------
# Route 5 – Statistics page  (uses ElementTree, as required)
# ---------------------------------------------------------------------------
@app.route("/stats")
def stats():
    """
    Displays per-line statistics (cheapest / most expensive trip)
    and a count of trips per train type.
    Both computed with xml.etree.ElementTree.
    """
    line_stats, type_counts = compute_statistics()
    return render_template("stats.html",
                           line_stats=line_stats,
                           type_counts=type_counts)


# ===========================================================================
# ENTRY POINT
# ===========================================================================
if __name__ == "__main__":
    # debug=True reloads the server on code changes (development mode only)
    app.run(debug=True)
