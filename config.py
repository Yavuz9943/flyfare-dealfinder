"""Einstellungen für den Flyfare Deal-Finder.

Hier änderst du Ziele, Stufen und die Deal-Regel – der Rest des Programms
liest alles von hier.
"""

# Abflughafen (später weitere, z. B. "MUC", "DUS")
ORIGIN = "FRA"
ORIGIN_NAME = "Frankfurt"

# Ziele: IATA-Code -> (Name, Stufe)
#   A = jeden Tag prüfen
#   B = jeden 2. Tag
#   C = 2x pro Woche (Montag und Donnerstag)
DESTINATIONS = {
    # Stufe A – große Ziele
    "IST": ("Istanbul Airport", "A"),
    "SAW": ("Istanbul Sabiha Gökçen", "A"),
    "AYT": ("Antalya", "A"),
    "ESB": ("Ankara", "A"),
    "ADB": ("Izmir", "A"),
    "COV": ("Adana-Mersin (Çukurova)", "A"),
    "ASR": ("Kayseri", "A"),
    "GZT": ("Gaziantep", "A"),
    "TZX": ("Trabzon", "A"),
    "DIY": ("Diyarbakır", "A"),
    "DLM": ("Dalaman", "A"),
    "BJV": ("Bodrum", "A"),
    # Stufe B – wichtige Heimatflughäfen
    "SZF": ("Samsun", "B"),
    "MLX": ("Malatya", "B"),
    "KYA": ("Konya", "B"),
    "HTY": ("Hatay", "B"),
    "ERZ": ("Erzurum", "B"),
    "VAN": ("Van", "B"),
    "GNY": ("Şanlıurfa", "B"),
    "MQM": ("Mardin", "B"),
    "EZS": ("Elazığ", "B"),
    "KCM": ("Kahramanmaraş", "B"),
    "VAS": ("Sivas", "B"),
    "OGU": ("Ordu-Giresun", "B"),
    "RZV": ("Rize-Artvin", "B"),
    "DNZ": ("Denizli", "B"),
    "GZP": ("Gazipaşa-Alanya", "B"),
    # Stufe C – kleinere Ziele
    "NAV": ("Kapadokya (Nevşehir)", "C"),
    "EDO": ("Edremit", "C"),
    "AOE": ("Eskişehir", "C"),
    "ERC": ("Erzincan", "C"),
    "BAL": ("Batman", "C"),
    "ADF": ("Adıyaman", "C"),
    "AJI": ("Ağrı", "C"),
    "KSY": ("Kars", "C"),
    "MSR": ("Muş", "C"),
    "BGG": ("Bingöl", "C"),
    "TJK": ("Tokat", "C"),
    "ISE": ("Isparta", "C"),
    "KCO": ("Kocaeli", "C"),
    "BZI": ("Balıkesir", "C"),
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

# Deal-Regel: so viel günstiger als der normale Preis muss ein Flug sein
MIN_DISCOUNT = 0.25          # 25 %
# Ohne Googles Preisspanne: Vergleich mit eigenen gespeicherten Preisen,
# aber erst ab so vielen Messungen für die Strecke
MIN_HISTORY_POINTS = 5

# Für die Familienrechnung
FAMILY_SIZE = 4

# Sicherheitsgrenze: höchstens so viele SerpApi-Suchen pro Lauf.
# Kostenloser Plan = 250 Suchen/Monat, 2 Läufe am Tag -> 4 pro Lauf.
# Bezahlter Plan (5.000/Monat) -> z. B. 80.
MAX_SEARCHES_PER_RUN = 4

# Vorfilter über Travelpayouts (kostenlos): so viele Monate im Voraus scannen
SCAN_MONTHS_AHEAD = 6
# Ab so viel unter dem üblichen Preis der Strecke gilt ein Scan-Treffer als
# Kandidat, der mit SerpApi nachgeprüft wird
SCAN_MIN_DISCOUNT = 0.25
# Scan-Verlauf so viele Tage aufheben
SCAN_KEEP_DAYS = 60
TRAVELPAYOUTS_URL = "https://api.travelpayouts.com/aviasales/v3/prices_for_dates"

SERPAPI_URL = "https://serpapi.com/search.json"
CURRENCY = "EUR"
LANG = "de"
COUNTRY = "de"
