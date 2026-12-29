RASHIS = ["Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya", "Tula", "Vrishchika", "Dhanu", "Makara", "Kumbha", "Meena"]
NAKSHATRAS = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"]

def classify(longitude: float) -> dict:
    lon = longitude % 360.0
    nak_width = 360.0 / 27
    index = min(26, int(lon / nak_width))
    within = lon - index * nak_width
    return {"rashi": RASHIS[min(11, int(lon / 30))], "nakshatra": NAKSHATRAS[index], "pada": min(4, int(within / (nak_width / 4)) + 1)}

