"""Einstellungen für den Flyfare Deal-Finder.

Hier änderst du Ziele, Stufen und die Deal-Regel – der Rest des Programms
liest alles von hier.
"""

# Abflughafen (später weitere, z. B. "MUC", "DUS")
ORIGIN = "FRA"
ORIGIN_NAME = "Frankfurt"

# Ziele, sortiert nach geschätzter Nachfrage ab Deutschland (wichtigste zuerst).
# IATA-Code -> (Name, Stufe)
#   A = jeden Tag prüfen
#   B = jeden 2. Tag
#   C = 2x pro Woche (Montag und Donnerstag)
# Kleine Flughäfen mit wenig Verbindungen sind bewusst raus (bei Bedarf wieder rein).
DESTINATIONS = {
    # Stufe A – größte Nachfrage
    "AYT": ("Antalya", "A"),
    "IST": ("Istanbul Airport", "A"),
    "SAW": ("Istanbul Sabiha Gökçen", "A"),
    "ADB": ("Izmir", "A"),
    "ESB": ("Ankara", "A"),
    "ASR": ("Kayseri", "A"),
    "GZT": ("Gaziantep", "A"),
    "COV": ("Adana-Mersin (Çukurova)", "A"),
    # Stufe B – hohe Nachfrage
    "DLM": ("Dalaman", "B"),
    "BJV": ("Bodrum", "B"),
    "TZX": ("Trabzon", "B"),
    "DIY": ("Diyarbakır", "B"),
    "KYA": ("Konya", "B"),
    "SZF": ("Samsun", "B"),
    # Stufe C – mittlere Nachfrage
    "MLX": ("Malatya", "C"),
    "GZP": ("Gazipaşa-Alanya", "C"),
    "HTY": ("Hatay", "C"),
    "ERZ": ("Erzurum", "C"),
    "VAN": ("Van", "C"),
    "GNY": ("Şanlıurfa", "C"),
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
REGIONS = {
    "Türkei":    {"gut": 0.20, "top": 0.30, "fehler": 0.55},
    "Europa":    {"gut": 0.30, "top": 0.45, "fehler": 0.65},
    "Fernreise": {"gut": 0.40, "top": 0.55, "fehler": 0.75},
}
DEFAULT_REGION = "Türkei"
# Ziele außerhalb der Türkei hier eintragen, z. B. "BKK": "Fernreise"
REGION_OF = {}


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
# Scan-Verlauf so viele Tage aufheben (pro Tag, Ziel und Monat nur der Bestpreis)
SCAN_KEEP_DAYS = 45
TRAVELPAYOUTS_URL = "https://api.travelpayouts.com/aviasales/v3/prices_for_dates"

SERPAPI_URL = "https://serpapi.com/search.json"
CURRENCY = "EUR"
LANG = "de"
COUNTRY = "de"
