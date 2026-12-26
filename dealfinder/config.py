"""Einstellungen für den Flyfare Deal-Finder.

Hier änderst du Ziele, Stufen und die Deal-Regel – der Rest des Programms
liest alles von hier.
"""

# Abflughafen (später weitere, z. B. "MUC", "DUS")
ORIGIN = "FRA"
ORIGIN_NAME = "Frankfurt"

# Ziele ab Frankfurt. IATA-Code -> (Name, Stufe)
#   A = jeden Tag prüfen, B = jeden 2. Tag, C = 2x pro Woche (Mo + Do)
# Reihenfolge = Wichtigkeit (wichtigste zuerst). Die Region steht in REGION_OF.
DESTINATIONS = {
    # --- Stufe A: größte Nachfrage oder große Preissprünge ---
    "AYT": ("Antalya", "A"),
    "PMI": ("Palma de Mallorca", "A"),
    "IST": ("Istanbul Airport", "A"),
    "BKK": ("Bangkok", "A"),
    "JFK": ("New York", "A"),
    "BCN": ("Barcelona", "A"),
    "SAW": ("Istanbul Sabiha Gökçen", "A"),
    "DXB": ("Dubai", "A"),
    # --- Stufe B ---
    "LIS": ("Lissabon", "B"),
    "FCO": ("Rom", "B"),
    "ATH": ("Athen", "B"),
    "TFS": ("Teneriffa", "B"),
    "CUN": ("Cancún", "B"),
    "ADB": ("Izmir", "B"),
    "ESB": ("Ankara", "B"),
    "HND": ("Tokio", "B"),
    "DPS": ("Bali", "B"),
    "LHR": ("London", "B"),
    # --- Stufe C ---
    "HER": ("Kreta (Heraklion)", "C"),
    "MAD": ("Madrid", "C"),
    "PUJ": ("Punta Cana", "C"),
    "MLE": ("Malediven", "C"),
    "ASR": ("Kayseri", "C"),
    "GZT": ("Gaziantep", "C"),
    "COV": ("Adana-Mersin (Çukurova)", "C"),
    "DLM": ("Dalaman", "C"),
    "BJV": ("Bodrum", "C"),
    "TZX": ("Trabzon", "C"),
}

# Reisedaten: Jeden Tag wird eine andere Kombination geprüft, damit über
# die Woche viele Zeiträume abgedeckt sind.
#   (Abflug in X Wochen, Reisedauer in Tagen)
DATE_WINDOWS = [
    (3, 4),    # Kurztrip in 3 Wochen
    (5, 7),    # 1 Woche in gut einem Monat
    (8, 7),
    (10, 14),  # 2 Wochen in 2,5 Monaten
    (14, 14),
    (18, 21),  # 3 Wochen Heimaturlaub
    (24, 21),
]

# Wie gut ein Rabatt ist, hängt vom Ziel ab: Türkei-Flüge schwanken wenig,
# Fernreisen stark. Pro Region drei Stufen (Rabatt gegenüber dem Normalpreis):
#   gut    = "Guter Preis"  – nur in der Übersicht, nicht an Kunden
#   top    = "Top-Deal"     – wird verschickt
#   fehler = "Fehlerpreis"  – sofort verschicken, oft schnell weg
#   gut_low = "Guter Preis" schon ab hier, wenn Google den Preis selbst als
#             "niedrig" einstuft
REGIONS = {
    "Türkei":    {"gut": 0.20, "gut_low": 0.15, "top": 0.30, "fehler": 0.55},
    "Europa":    {"gut": 0.30, "gut_low": 0.25, "top": 0.45, "fehler": 0.65},
    "Fernreise": {"gut": 0.40, "gut_low": 0.30, "top": 0.55, "fehler": 0.75},
}
DEFAULT_REGION = "Türkei"
REGION_OF = {
    **{c: "Europa" for c in ("PMI", "BCN", "LIS", "FCO", "ATH", "TFS", "LHR", "HER", "MAD")},
    **{c: "Fernreise" for c in ("BKK", "JFK", "DXB", "CUN", "HND", "DPS", "PUJ", "MLE")},
}


def region(dest: str) -> str:
    return REGION_OF.get(dest, DEFAULT_REGION)


# Normalpreis aus Googles Preisverlauf (echte vergangene Preise für genau
# diese Reisedaten) – erst ab so vielen Verlaufspunkten
MIN_GOOGLE_HISTORY = 7
# Ohne Google-Daten: Vergleich mit eigenen gespeicherten Preisen im selben
# Reisemonat, erst ab so vielen Messungen
MIN_HISTORY_POINTS = 5
# Top-Deals und Fehlerpreise höchstens mit so vielen Umstiegen
MAX_STOPS_TOP = 1

# Saison je Ziel wird aus den Preisen der nächsten 12 Monate berechnet:
# Monatspreis im Verhältnis zum Jahresschnitt
SEASON_HIGH = 1.15   # ab 15 % teurer als üblich = Hochsaison
SEASON_LOW = 0.90    # ab 10 % günstiger = Nebensaison

# Preiswächter (Kundenreisen aus data/watches.json)
WATCH_BOOK_DAYS = 21   # so kurz vor Abflug immer "Jetzt buchen"
WATCH_WAIT_DAYS = 60   # bei hohem Preis "Noch warten", wenn mehr als so viele Tage Zeit sind
WATCH_DROP = 0.05      # Preisrutsch ab 5 % gegenüber der letzten Prüfung -> erneut melden

# Für die Familienrechnung
FAMILY_SIZE = 4

# Sicherheitsgrenze: höchstens so viele SerpApi-Suchen pro Lauf.
# Kostenloser Plan = 250 Suchen/Monat, 2 Läufe am Tag -> 4 pro Lauf.
# Bezahlter Plan (5.000/Monat) -> z. B. 80.
MAX_SEARCHES_PER_RUN = 4

# Vorfilter über Travelpayouts (kostenlos): so viele Monate im Voraus scannen
# (12 = ganzes Jahr, daraus wird auch die Saison berechnet)
SCAN_MONTHS_AHEAD = 12
# Ein Scan-Treffer wird Kandidat, wenn er so viel unter dem üblichen Preis
# desselben Ziels im selben Reisemonat liegt wie die Stufe "gut" der Region.
# Dafür braucht es so viele frühere Scans dieses Monats:
SCAN_MIN_POINTS = 3
# Zusätzlich innerhalb eines Monats: der billigste Tag gegenüber den anderen
# Tagen desselben Monats (findet Ausreißer sofort, ohne Verlauf).
# Dafür braucht es so viele verschiedene Angebote im Monat:
SCAN_MIN_OFFERS = 5
# Scan-Verlauf so viele Tage aufheben (pro Tag, Ziel und Monat nur der Bestpreis)
SCAN_KEEP_DAYS = 45
TRAVELPAYOUTS_URL = "https://api.travelpayouts.com/aviasales/v3/prices_for_dates"

SERPAPI_URL = "https://serpapi.com/search.json"
CURRENCY = "EUR"
LANG = "de"
COUNTRY = "de"
