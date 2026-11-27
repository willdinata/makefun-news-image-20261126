#!/usr/bin/env python3
import os
import io
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Canvas setup
CANVAS_SIZE = 1024
SURROUND_COLOR = (17, 20, 27)    # #11141B
SHEET_COLOR = (247, 241, 228)    # #F7F1E4
INK_COLOR = (20, 24, 31)         # #14181F
BODY_COLOR = (58, 63, 69)        # #3A3F45
MUTED_RED = (166, 58, 46)        # #A63A2E
RULE_COLOR = (206, 196, 172)     # #CEC4AC
DEEP_SLATE = (35, 42, 53)

CONTINENT_COLORS = {
    "AMERICAS": (176, 58, 48),    # #B03A30
    "EUROPE": (46, 90, 136),      # #2E5A88
    "ME": (200, 127, 36),         # #C87F24
    "ASIA": (123, 94, 167),       # #7B5EA7
    "AFRICA": (55, 123, 84),      # #377B54
    "OCEANIA": (18, 128, 138),    # #12808A
    "GLOBAL": (14, 104, 112),     # #0E6870
    "GSPACE": (76, 76, 76),       # #4C4C4C
}

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"

FONT_SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
FONT_SERIF_REG = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
FONT_SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FONT_SANS_REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

def get_font(path, size):
    return ImageFont.truetype(path, size)

def wrap_text(draw, text, font, max_width):
    words = text.split()
    if not words:
        return []
    lines = []
    current_line = words[0]
    for word in words[1:]:
        test_line = current_line + " " + word
        if draw.textlength(test_line, font=font) <= max_width:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = word
    lines.append(current_line)
    return lines

LEADS_DATA = [
    {
        "id": 1,
        "tag": "EUROPE · UKRAINE WAR",
        "continent": "EUROPE",
        "confidence": "CONFIRMED",
        "source": "Reuters · Euronews",
        "ribbon": "KYIV · MALL STRUCK, GRAIN SHIPS HIT",
        "headline": "Russian missiles hit Kyiv mall and Odesa grain ships",
        "description": "Ballistic missiles wounded seven at a Kyiv shopping centre and struck grain ships off Odesa carrying some 100,000 tonnes of grain.",
        "why": "Why it matters: the Black Sea grain corridor is again a front line in the war.",
        "lonlat": (31.0, 50.4),
        "asset": "lead1.jpg"
    },
    {
        "id": 2,
        "tag": "MIDDLE EAST · IRAN WAR",
        "continent": "ME",
        "confidence": "REPORTED",
        "source": "BBC · Reuters",
        "ribbon": "KUWAIT · DRONE DEBRIS KILLS TWO",
        "headline": "Drone debris kills two Italian technicians in Kuwait",
        "description": "Debris from downed Iranian drones killed two Italian Rheinmetall technicians at a Kuwaiti air-defence site; Tehran denies any role.",
        "why": "Why it matters: the Iran air war is now killing allied personnel in a third country.",
        "lonlat": (47.5, 29.3),
        "asset": "lead2.jpg"
    },
    {
        "id": 3,
        "tag": "N. AMERICA · WEATHER",
        "continent": "AMERICAS",
        "confidence": "CONFIRMED",
        "source": "AP · Reuters",
        "ribbon": "US EAST · PARADE POSTPONED",
        "headline": "Nor'easter blacks out a million homes, halts Macy's parade",
        "description": "A Thanksgiving nor'easter cut power to some 900,000–1,000,000 customers and postponed Macy's 100th parade to Saturday — a first in its history.",
        "why": "Why it matters: the storm shut down America's busiest travel holiday at its peak.",
        "lonlat": (-74.0, 40.7),
        "asset": "lead3.jpg"
    }
]

TILES_DATA = [
    {
        "id": 4, "tag": "US · TRADE", "continent": "AMERICAS", "confidence": "REPORTED", "source": "Reuters · AP",
        "ribbon": "WASHINGTON · SECTION 301", "headline": "US proposes 15–25% tariffs on 14 economies",
        "description": "USTR's Section 301 plan targets \"excess capacity\": China 20%, India 25%, EU and Japan 15%. Not yet in force.",
        "why": "Why: a new front in the trade war, aimed at allies and rivals alike.", "lonlat": (-77.0, 38.9), "asset": "tile4.jpg"
    },
    {
        "id": 5, "tag": "EAST ASIA · NUCLEAR", "continent": "ASIA", "confidence": "REPORTED", "source": "KCNA via Yonhap",
        "ribbon": "PYONGYANG · NUCLEAR TOUR", "headline": "Kim tours nuclear plants, orders wider deployment",
        "description": "Kim Jong Un inspected nuclear facilities and called for tactical nuclear weapons to be deployed more widely.",
        "why": "Why: Pyongyang is normalising battlefield nuclear weapons.", "lonlat": (125.8, 39.0), "asset": "tile5.jpg"
    },
    {
        "id": 6, "tag": "AFRICA · HEALTH", "continent": "AFRICA", "confidence": "OFFICIAL", "source": "Reuters",
        "ribbon": "DR CONGO · 12,021 CASES", "headline": "Congo Ebola outbreak passes 12,000 cases",
        "description": "Cases reached 12,021 with 5,904 dead — now the second-largest Ebola outbreak ever recorded.",
        "why": "Why: the outbreak is outgrowing the response meant to contain it.", "lonlat": (23.0, -2.5), "asset": "tile6.jpg"
    },
    {
        "id": 7, "tag": "AFRICA · JUSTICE", "continent": "AFRICA", "confidence": "CONFIRMED", "source": "Reuters",
        "ribbon": "NAIROBI · COURT HALTS SITE", "headline": "Kenya court halts US-backed Ebola quarantine site",
        "description": "The High Court ruled the US-backed quarantine site breaches the constitution and stopped its construction.",
        "why": "Why: a legal check on foreign-run health security projects.", "lonlat": (36.8, -1.3), "asset": "tile7.jpg"
    },
    {
        "id": 8, "tag": "EUROPE · ECB", "continent": "EUROPE", "confidence": "CONFIRMED", "source": "Euronews · AFP",
        "ribbon": "FRANKFURT · LAGARDE SUCCESSOR", "headline": "Hernández de Cos chosen to succeed Lagarde at ECB",
        "description": "Eurozone governments picked Spain's Hernández de Cos as the next president of the European Central Bank.",
        "why": "Why: he will set interest rates for 350 million people.", "lonlat": (8.7, 50.1), "asset": "tile8.jpg"
    },
    {
        "id": 9, "tag": "ASIA · DISASTER", "continent": "ASIA", "confidence": "REPORTED", "source": "AP · Basarnas",
        "ribbon": "BOGOR · MINE FLOODED", "headline": "Flooded Bogor gold mine: toll in teens, more missing",
        "description": "Floodwater filled an illegal gold mine in Bogor, West Java; the death toll is in the teens, with 10–17 miners still missing.",
        "why": "Why: illegal mines keep killing despite repeated crackdowns.", "lonlat": (106.8, -6.6), "asset": "tile9.jpg"
    },
    {
        "id": 10, "tag": "SE ASIA · DISASTER", "continent": "ASIA", "confidence": "CONFIRMED", "source": "BBC · CNA",
        "ribbon": "BANGKOK · REFINERY FIRE", "headline": "Blast and fire at Bangkok refinery injure nine",
        "description": "An explosion at the Bangchak refinery injured nine people, three critically; the plant has been shut down.",
        "why": "Why: a key fuel plant for the capital is offline indefinitely.", "lonlat": (100.5, 13.75), "asset": "tile10.jpg"
    },
    {
        "id": 11, "tag": "MIDDLE EAST · GAZA", "continent": "ME", "confidence": "REPORTED", "source": "AP · France 24",
        "ribbon": "DEIR AL-BALAH · STRIKE", "headline": "Israeli strike kills senior Hamas official in Gaza",
        "description": "A strike in Deir al-Balah killed senior Hamas official Khaled Abu Nada; nine people were killed in Gaza strikes across the day.",
        "why": "Why: targeted killings continue despite ceasefire pressure.", "lonlat": (34.3, 31.4), "asset": "tile11.jpg"
    },
    {
        "id": 12, "tag": "EAST ASIA · ECONOMY", "continent": "ASIA", "confidence": "OFFICIAL", "source": "Reuters · Yonhap",
        "ribbon": "SEOUL · RATE UP TO 3.25%", "headline": "Bank of Korea hikes rate to 3.25% on chip boom",
        "description": "The central bank raised its key rate 25bp to 3.25% and lifted its 2027 growth outlook to 4.1% on booming chip exports.",
        "why": "Why: Korea is tightening while others ease — a chip-cycle signal.", "lonlat": (127.0, 37.6), "asset": "tile12.jpg"
    },
    {
        "id": 13, "tag": "MIDDLE EAST · HORMUZ", "continent": "ME", "confidence": "CLAIM", "source": "UKMTO · Reuters",
        "ribbon": "KHASAB · TANKER CLAIM", "headline": "Iran claims two tankers mined near Khasab",
        "description": "The IRGC says two tankers hit mines near Khasab, Oman, and a blast was logged near a tanker west of Dubai. The claim is unverified.",
        "why": "Why: even an unverified claim can spike oil and shipping insurance.", "lonlat": (56.2, 26.2), "asset": "tile13.jpg"
    }
]

ALSO_DATA = [
    {
        "id": 14, "continent": "EUROPE", "prefix": "London:",
        "line": "UK net migration falls to 77,000 — the lowest since 1997. (ONS)", "lonlat": (-0.1, 51.5)
    },
    {
        "id": 15, "continent": "EUROPE", "prefix": "Brussels:",
        "line": "EU summit ends with no deal on the €1.6tn budget or the €45bn Kyiv loan. (Reuters)", "lonlat": (4.35, 50.85)
    },
    {
        "id": 16, "continent": "AMERICAS", "prefix": "Washington:",
        "line": "FCC clears SpaceX plan for up to one million orbital data-centre satellites. (Reuters)", "lonlat": (-77.0, 38.9)
    },
    {
        "id": 17, "continent": "AMERICAS", "prefix": "Washington:",
        "line": "Trump tells Putin to \"pull back\" in Europe; calls revised US GDP data \"fake\". (Reuters)", "lonlat": (-76.2, 39.2)
    },
    {
        "id": 18, "continent": "ASIA", "prefix": "New Delhi:",
        "line": "India marks 18 years since the 26/11 Mumbai attacks that killed 166. (PTI)", "lonlat": (77.2, 28.6)
    },
    {
        "id": 19, "continent": "EUROPE", "prefix": "Geneva:",
        "line": "Gukesh–Sindarov world chess title match reaches Game 3, level after two draws. (FIDE)", "lonlat": (6.1, 46.2)
    },
    {
        "id": 20, "continent": "OCEANIA", "prefix": "Canberra:",
        "line": "Australia will miss its 2035 emissions target; Q3 investment jumps 12.2%. (ABS)", "lonlat": (149.1, -35.3)
    },
    {
        "id": 21, "continent": "AMERICAS", "prefix": "Buenos Aires:",
        "line": "Argentina's economy enters a technical recession. (Reuters)", "lonlat": (-58.4, -34.6)
    },
    {
        "id": 22, "continent": "EUROPE", "prefix": "Paris:",
        "line": "Gérard Depardieu is ordered to stand trial for rape. (AFP)", "lonlat": (2.35, 48.85)
    },
    {
        "id": 23, "continent": "ME", "prefix": "Baghdad:",
        "line": "Court jails eight French nationals for life over Islamic State membership. (Reuters)", "lonlat": (44.4, 33.3)
    },
    {
        "id": 24, "continent": "ME", "prefix": "Jerusalem:",
        "line": "Eisenkot strikes a coalition deal with the Democrats. (Reuters)", "lonlat": (35.2, 31.8)
    },
    {
        "id": 25, "continent": "AFRICA", "prefix": "Nairobi:",
        "line": "Cult leader convicted on terrorism charges. (Reuters)", "lonlat": (36.8, -1.3)
    },
    {
        "id": 26, "continent": "EUROPE", "prefix": "Stockholm:",
        "line": "Centre Party leader backs a right-wing prime minister. (Reuters)", "lonlat": (18.1, 59.3)
    },
    {
        "id": 27, "continent": "AFRICA", "prefix": "Bissau:",
        "line": "Guinea-Bissau's junta scraps the December election, delays vote to Nov 2028. (AP)", "lonlat": (-15.6, 11.9)
    },
    {
        "id": 28, "continent": "ASIA", "prefix": "Hong Kong:",
        "line": "Hong Kong marks one year since the Tai Po fire that killed 168. (SCMP)", "lonlat": (114.2, 22.3)
    },
    {
        "id": 29, "continent": "ASIA", "prefix": "Dhaka:",
        "line": "400 garment factories stay shut after wage protests; minimum wage up 36% to Tk17,000. (AFP)", "lonlat": (90.4, 23.8)
    },
    {
        "id": 30, "continent": "ME", "prefix": "Jazan:",
        "line": "Projectile hits a Saudi refinery; one Nepalese worker is killed and operations halt. (Reuters)", "lonlat": (42.7, 17.0)
    },
    {
        "id": 31, "continent": "EUROPE", "prefix": "Warsaw:",
        "line": "NATO deploys AWACS to monitor Polish airspace after a missile crash. (Reuters)", "lonlat": (21.0, 52.2)
    },
    {
        "id": 32, "continent": "EUROPE", "prefix": "Madrid:",
        "line": "Spain heads to snap elections on Sun 29 Nov after Sánchez calls an early vote. (Reuters)", "lonlat": (-3.7, 40.4)
    },
    {
        "id": 33, "continent": "EUROPE", "prefix": "Cologne:",
        "line": "Germany arrests two Iraqi suspects over a plot to attack synagogues. (AP)", "lonlat": (7.0, 50.9)
    },
    {
        "id": 34, "continent": "AMERICAS", "prefix": "New York:",
        "line": "The Dow Jones tops 50,000 for the first time. (AP)", "lonlat": (-74.0, 40.7)
    },
    {
        "id": 35, "continent": "EUROPE", "prefix": "Brussels:",
        "line": "Five European nations order 430 CV90 combat vehicles in a joint buy. (Reuters)", "lonlat": (4.35, 50.85)
    },
    {
        "id": 36, "continent": "EUROPE", "prefix": "The Hague:",
        "line": "Myanmar rejects parts of the ICJ's Rohingya genocide ruling. (AP)", "lonlat": (4.3, 52.1)
    },
    {
        "id": 37, "continent": "AMERICAS", "prefix": "Miami:",
        "line": "A FedEx cargo plane overruns the runway, closing all but one runway. (AP)", "lonlat": (-80.2, 25.8)
    },
    {
        "id": 38, "continent": "ME", "prefix": "Cairo:",
        "line": "Qatari and Egyptian leaders discuss the Gaza ceasefire. (Reuters)", "lonlat": (31.2, 30.0)
    },
    {
        "id": 39, "continent": "ME", "prefix": "Kirkuk:",
        "line": "Kurdish protests erupt as Iraq takes control of oil and borders. (Reuters)", "lonlat": (44.4, 35.5)
    },
    {
        "id": 40, "continent": "GSPACE", "prefix": "Space:",
        "line": "ESA images the stadium-size crater left by NASA's DART asteroid impact. (ESA)", "lonlat": (-25.0, 63.0)
    },
    {
        "id": 41, "continent": "AMERICAS", "prefix": "Washington:",
        "line": "A second federal judge blocks Trump's birthright-citizenship order. (AP)", "lonlat": (-77.5, 38.3)
    },
    {
        "id": 42, "continent": "EUROPE", "prefix": "Oslo:",
        "line": "Norway blames Russian hackers for a dam malfunction. (Reuters)", "lonlat": (10.7, 59.9)
    },
    {
        "id": 43, "continent": "ASIA", "prefix": "Tokyo:",
        "line": "Japan orders Chinese vessels out of the disputed Senkaku Islands. (AP)", "lonlat": (139.7, 35.7)
    },
    {
        "id": 44, "continent": "EUROPE", "prefix": "Bucharest:",
        "line": "Romania charges opposition leader George Simion with inciting election violence. (AP)", "lonlat": (26.1, 44.4)
    },
    {
        "id": 45, "continent": "ME", "prefix": "Jerusalem:",
        "line": "Israeli judges urge prosecutors to drop the bribery case against Netanyahu. (Reuters)", "lonlat": (34.9, 31.5)
    },
    {
        "id": 46, "continent": "ME", "prefix": "Riyadh:",
        "line": "Saudi-led coalition intercepts two Houthi missiles bound for Riyadh. (Reuters)", "lonlat": (46.7, 24.6)
    },
    {
        "id": 47, "continent": "AFRICA", "prefix": "Niamey:",
        "line": "Suspected militants kill 13 soldiers in southwest Niger. (Reuters)", "lonlat": (2.1, 13.5)
    },
    {
        "id": 48, "continent": "GSPACE", "prefix": "Culture:",
        "line": "Duran Duran guitarist Andy Taylor dies at 65. (AP)", "lonlat": (-1.6, 54.9)
    }
]

WORLD_LAND = [
 # North America
 [(-168,66),(-155,71),(-141,70),(-130,70),(-120,69),(-110,68),(-100,69),(-95,69),(-90,66),(-86,62),(-84,58),(-90,54),(-94,52),(-92,49),(-86,48),(-80,46),(-76,44),(-71,44),(-69,42),(-72,40),(-74,38),(-75,36),(-77,34),(-79,33),(-80,31),(-81,28),(-80,25),(-82,23),(-85,21),(-88,21),(-91,19),(-94,17),(-95,16),(-92,15),(-88,14),(-85,12),(-83,9),(-79,9),(-84,12),(-88,14),(-92,15),(-97,16),(-100,18),(-103,20),(-105,21),(-107,23),(-110,24),(-112,27),(-114,30),(-117,33),(-120,35),(-122,38),(-124,42),(-124,46),(-128,52),(-133,56),(-140,60),(-150,59),(-158,56),(-162,60),(-166,62)],
 # Greenland
 [(-46,60),(-42,61),(-38,64),(-32,67),(-28,70),(-22,70),(-20,73),(-25,77),(-32,79),(-40,80),(-48,79),(-54,76),(-56,72),(-54,68),(-53,64),(-51,61)],
 # South America
 [(-78,7),(-75,10),(-70,12),(-64,11),(-60,9),(-54,6),(-51,4),(-50,1),(-46,-1),(-42,-3),(-36,-6),(-35,-8),(-37,-11),(-39,-14),(-40,-18),(-41,-22),(-46,-24),(-49,-28),(-52,-32),(-55,-35),(-58,-38),(-60,-40),(-62,-42),(-64,-45),(-65,-47),(-66,-50),(-68,-52),(-69,-54),(-71,-54),(-73,-52),(-74,-50),(-74,-45),(-73,-40),(-72,-34),(-71,-29),(-70,-24),(-70,-19),(-74,-15),(-76,-12),(-78,-8),(-80,-5),(-80,-1),(-79,3),(-77,5)],
 # Eurasia (southern seas carved by WORLD_WATER_CUTS)
 [(-9,37),(-8,39),(-9,43),(-5,44),(-2,45),(-1,47),(-3,49),(0,50),(2,51),(4,52),(6,53),(8,54),(9,55),(8,57),(10,58),(6,58),(5,60),(6,62),(10,64),(14,66),(19,69),(26,71),(33,70),(42,68),(50,68),(58,69),(66,69),(72,70),(80,72),(90,74),(100,76),(110,74),(118,73),(128,72),(138,72),(148,71),(156,70),(162,67),(170,66),(178,65),(178,63),(170,61),(162,60),(160,57),(157,53),(155,50),(152,47),(148,45),(144,43),(142,40),(140,37),(137,35),(133,34),(130,33),(127,34),(124,32),(122,30),(121,27),(119,24),(115,22),(111,21),(108,19),(107,16),(106,10),(105,7),(103,5),(101,6),(99,8),(98,11),(97,15),(95,16),(93,20),(91,22),(89,22),(87,21),(85,19),(83,17),(81,15),(80,13),(78,9),(77,8),(76,10),(75,13),(73,17),(72,20),(70,22),(67,24),(64,25),(61,25),(58,26),(56,27),(54,26),(52,24),(50,24),(49,27),(48,30),(47,29),(45,28),(43,30),(42,33),(40,35),(37,36),(35,36),(34,33),(34,30),(35,27),(36,24),(38,21),(40,17),(42,14),(43,12),(45,12),(48,12),(52,14),(55,16),(57,18),(59,21),(59,23),(57,25),(55,26),(52,27),(50,29),(48,31),(45,30),(42,34),(39,36),(36,36),(33,36),(30,36),(27,37),(24,38),(22,37),(20,38),(19,40),(16,38),(15,40),(13,42),(12,44),(10,44),(8,44),(6,43),(3,43),(1,41),(0,39),(-2,37)],
 # UK
 [(-5,50),(-3,53),(-2,55),(-3,57),(-5,58),(-7,57),(-6,55),(-6,53),(-5,51)],
 # Ireland
 [(-6,52),(-6,54),(-8,55),(-10,54),(-10,52),(-8,51)],
 # Japan
 [(130,31),(132,33),(134,34),(136,35),(138,36),(140,37),(140,39),(141,41),(141,43),(142,44),(143,43),(142,41),(140,39),(139,37),(137,35),(135,34),(133,33),(131,32)],
 # Sumatra
 [(95,5),(98,3),(101,1),(103,-2),(105,-4),(106,-6),(104,-5),(101,-2),(99,1),(96,3)],
 # Borneo
 [(109,1),(111,2),(114,3),(117,4),(119,2),(118,0),(116,-2),(113,-3),(110,-2),(109,0)],
 # Java
 [(106,-6),(109,-6),(112,-7),(114,-8),(114,-9),(110,-8),(107,-8),(106,-7)],
 # Sulawesi
 [(119,0),(120,1),(121,0),(120,-1),(119,-2),(120,-4),(121,-5),(120,-4),(119,-2),(118,-1)],
 # New Guinea
 [(131,-1),(134,-2),(137,-2),(140,-3),(143,-4),(146,-6),(148,-8),(147,-9),(144,-8),(141,-8),(138,-7),(135,-4),(132,-3),(130,-2)],
 # Philippines
 [(120,14),(121,16),(122,18),(122,17),(121,15),(120,13)],
 # Africa
 [(-6,35),(-2,35),(3,37),(9,37),(11,34),(15,32),(20,32),(25,32),(30,31),(32,31),(33,30),(34,28),(35,26),(36,23),(37,21),(38,19),(39,16),(40,14),(42,12),(43,11),(46,11),(49,11),(51,12),(49,10),(46,6),(43,2),(41,-2),(40,-6),(40,-11),(39,-16),(38,-20),(37,-24),(35,-27),(33,-28),(30,-30),(27,-33),(24,-34),(20,-35),(18,-34),(17,-31),(16,-27),(15,-24),(14,-20),(13,-15),(13,-10),(12,-6),(12,-2),(10,2),(9,4),(6,4),(2,5),(-2,5),(-6,4),(-9,4),(-12,7),(-14,9),(-16,12),(-17,14),(-17,17),(-16,20),(-16,23),(-15,26),(-14,28),(-11,30),(-9,32),(-7,34)],
 # Madagascar
 [(44,-16),(46,-15),(48,-14),(50,-16),(49,-18),(48,-21),(47,-24),(45,-25),(44,-24),(43,-21),(43,-18)],
 # Australia
 [(113,-22),(114,-26),(115,-31),(115,-34),(117,-35),(120,-34),(124,-33),(129,-32),(132,-32),(134,-33),(136,-35),(138,-35),(139,-37),(141,-38),(144,-38),(147,-38),(149,-37),(150,-35),(151,-33),(153,-30),(153,-26),(151,-23),(149,-20),(146,-18),(143,-15),(142,-12),(142,-11),(141,-13),(140,-17),(139,-18),(136,-15),(135,-13),(136,-12),(134,-11),(132,-11),(130,-12),(127,-13),(125,-15),(123,-17),(121,-19),(118,-20),(115,-21)],
 # New Zealand
 [(167,-45),(169,-44),(171,-43),(173,-42),(174,-40),(175,-38),(176,-37),(175,-39),(174,-41),(172,-43),(169,-45),(167,-46)],
]

WORLD_WATER_CUTS = [
 # Mediterranean
 [(-6,36),(0,37),(3,39),(7,40),(10,40),(13,39),(16,37),(19,36),(22,35),(26,34),(30,33),(33,33),(35,35),(36,36),(31,36),(27,36),(23,37),(19,38),(15,40),(11,42),(7,43),(3,41),(-1,38),(-4,36)],
 # Black Sea
 [(28,41),(32,42),(36,42),(40,42),(41,44),(40,46),(36,47),(32,46),(29,44),(28,42)],
 # Caspian Sea
 [(47,44),(50,44),(52,43),(53,41),(54,39),(53,37),(51,37),(50,39),(48,41),(47,43)],
 # Red Sea
 [(34,31),(35,29),(36,26),(38,23),(39,20),(41,17),(42,14),(43,12),(41,14),(39,18),(37,22),(35,26),(34,29)],
 # Persian Gulf
 [(48,30),(50,29),(51,27),(53,26),(55,26),(56,26),(54,24),(51,24),(49,26),(48,28)],
]

def render():
    img = Image.new("RGB", (CANVAS_SIZE, CANVAS_SIZE), SURROUND_COLOR)
    draw = ImageDraw.Draw(img)

    # Sheet background with rounded corners and drop shadow offset
    shadow_offset = 4
    draw.rounded_rectangle(
        [12 + shadow_offset, 12 + shadow_offset, 1012 + shadow_offset, 1012 + shadow_offset],
        radius=14,
        fill=(10, 12, 16)
    )
    draw.rounded_rectangle([12, 12, 1012, 1012], radius=14, fill=SHEET_COLOR)

    # Content margins: x from 32 to 992 (width 960)
    cx_min = 32
    cx_max = 992
    c_width = 960

    # Fonts
    f_masthead = get_font(FONT_SANS_BOLD, 12)
    f_date_head = get_font(FONT_SERIF_BOLD, 36)
    f_stat = get_font(FONT_SANS_BOLD, 10)
    f_timeline = get_font(FONT_SANS_BOLD, 9.5)
    f_lead_head = get_font(FONT_SERIF_BOLD, 15)
    f_lead_desc = get_font(FONT_SERIF_REG, 11)
    f_lead_why = get_font(FONT_SANS_REG, 9)
    f_lead_ribbon = get_font(FONT_SANS_BOLD, 9.5)
    f_tag = get_font(FONT_SANS_BOLD, 9.5)
    f_chip = get_font(FONT_SANS_BOLD, 8)
    f_source = get_font(FONT_SANS_REG, 8.5)

    f_tile_head = get_font(FONT_SERIF_BOLD, 11)
    f_tile_desc = get_font(FONT_SERIF_REG, 8.5)
    f_tile_why = get_font(FONT_SANS_REG, 8)
    f_tile_ribbon = get_font(FONT_SANS_BOLD, 7.5)

    f_section_head = get_font(FONT_SANS_BOLD, 10.5)
    f_also_prefix = get_font(FONT_SERIF_BOLD, 8.5)
    f_also_text = get_font(FONT_SERIF_REG, 8.5)
    f_also_num = get_font(FONT_SANS_BOLD, 7.5)
    f_pin_num = get_font(FONT_SANS_BOLD, 7.5)
    f_datecheck = get_font(FONT_SERIF_REG, 9)
    f_footer = get_font(FONT_SERIF_REG, 8.5)

    # 1. Masthead line
    y = 28
    draw.text((cx_min, y), "THE WORLD'S NEWS IN ONE PICTURE", font=f_masthead, fill=MUTED_RED)
    right_text = "48 STORIES · 6 CONTINENTS · ALL FROM THURSDAY"
    right_w = draw.textlength(right_text, font=f_masthead)
    draw.text((cx_max - right_w, y), right_text, font=f_masthead, fill=INK_COLOR)
    y += 19

    # 2. Date headline
    draw.text((cx_min, y), "Thursday 26 November 2026", font=f_date_head, fill=INK_COLOR)
    y += 42

    # Rules pairing (thick + thin)
    draw.line([(cx_min, y), (cx_max, y)], fill=INK_COLOR, width=3)
    y += 4
    draw.line([(cx_min, y), (cx_max, y)], fill=RULE_COLOR, width=1)
    y += 6

    # 3. Stat strip
    stat_box_h = 20
    draw.rectangle([cx_min, y, cx_max, y + stat_box_h], fill=INK_COLOR)
    stat_text = "≈1M US HOMES WITHOUT POWER · 12,021 EBOLA CASES IN DR CONGO · €1.6TN EU BUDGET UNDECIDED · ~100,000 T OF GRAIN ON STRUCK SHIPS · 15–25% US TARIFFS PROPOSED ON 14 ECONOMIES"
    stat_size = 10
    while stat_size > 6 and draw.textlength(stat_text, font=get_font(FONT_SANS_BOLD, stat_size)) > 936:
        stat_size -= 0.5
    f_stat_fit = get_font(FONT_SANS_BOLD, stat_size)
    stat_w = draw.textlength(stat_text, font=f_stat_fit)
    stat_x = cx_min + (c_width - stat_w) / 2
    draw.text((stat_x, y + 5), stat_text, font=f_stat_fit, fill=SHEET_COLOR)
    y += stat_box_h + 4

    # 4. Timeline ribbon
    time_box_h = 17
    draw.rectangle([cx_min, y, cx_max, y + time_box_h], fill=DEEP_SLATE)
    time_text = "THURSDAY AS IT UNFOLDED — SEOUL HIKES RATES → KYIV & ODESA STRUCK → DRONE DEBRIS KILLS TWO IN KUWAIT → BRUSSELS DEADLOCKED → NOR'EASTER PEAKS OVER THE US EAST"
    time_size = 9.5
    while time_size > 6 and draw.textlength(time_text, font=get_font(FONT_SANS_BOLD, time_size)) > 936:
        time_size -= 0.5
    f_time_fit = get_font(FONT_SANS_BOLD, time_size)
    time_w = draw.textlength(time_text, font=f_time_fit)
    time_x = cx_min + (c_width - time_w) / 2
    draw.text((time_x, y + 4), time_text, font=f_time_fit, fill=SHEET_COLOR)
    y += time_box_h + 6

    # 5. Leads row (3 columns, width 310, gutter 14)
    lead_col_w = 310
    lead_gutter = 14
    lead_panel_h = 96
    lead_y_start = y

    for i, lead in enumerate(LEADS_DATA):
        col_x = cx_min + i * (lead_col_w + lead_gutter)
        c_color = CONTINENT_COLORS.get(lead["continent"], INK_COLOR)

        # Asset image panel
        asset_path = ASSETS_DIR / lead["asset"]
        if asset_path.exists():
            try:
                im_asset = Image.open(asset_path).convert("RGB")
                iw, ih = im_asset.size
                target_aspect = lead_col_w / lead_panel_h
                curr_aspect = iw / ih
                if curr_aspect > target_aspect:
                    new_w = int(ih * target_aspect)
                    offset_x = (iw - new_w) // 2
                    im_asset = im_asset.crop((offset_x, 0, offset_x + new_w, ih))
                else:
                    new_h = int(iw / target_aspect)
                    offset_y = (ih - new_h) // 2
                    im_asset = im_asset.crop((0, offset_y, iw, offset_y + new_h))
                im_asset = im_asset.resize((lead_col_w, lead_panel_h), Image.Resampling.LANCZOS)
                img.paste(im_asset, (int(col_x), int(lead_y_start)))
            except Exception:
                draw.rectangle([col_x, lead_y_start, col_x + lead_col_w, lead_y_start + lead_panel_h], fill=(200, 200, 200))
        else:
            draw.rectangle([col_x, lead_y_start, col_x + lead_col_w, lead_y_start + lead_panel_h], fill=(200, 200, 200))

        # Bottom ribbon inside panel
        rib_h = 18
        rib_y = lead_y_start + lead_panel_h - rib_h
        dark_c = (max(0, c_color[0]-40), max(0, c_color[1]-40), max(0, c_color[2]-40))
        draw.rectangle([col_x, rib_y, col_x + lead_col_w, lead_y_start + lead_panel_h], fill=dark_c)
        rib_text = lead["ribbon"]
        rib_w = draw.textlength(rib_text, font=f_lead_ribbon)
        draw.text((col_x + (lead_col_w - rib_w)/2, rib_y + 3), rib_text, font=f_lead_ribbon, fill=(255, 255, 255))

        # Panel border
        draw.rectangle([col_x, lead_y_start, col_x + lead_col_w, lead_y_start + lead_panel_h], outline=RULE_COLOR, width=1)

        ly = lead_y_start + lead_panel_h + 6

        # Tag line: circle + tag + confidence chip + source
        circle_r = 5
        circle_center = (col_x + circle_r + 2, ly + 6)
        draw.ellipse([circle_center[0]-circle_r, circle_center[1]-circle_r, circle_center[0]+circle_r, circle_center[1]+circle_r], fill=c_color)
        draw.text((circle_center[0]-2, circle_center[1]-5), str(lead["id"]), font=f_chip, fill=(255, 255, 255))

        tag_x = circle_center[0] + circle_r + 6
        draw.text((tag_x, ly), lead["tag"], font=f_tag, fill=c_color)

        src_str = lead["source"]
        conf_str = lead["confidence"]
        src_w = draw.textlength(src_str, font=f_source)
        conf_w = draw.textlength(conf_str, font=f_chip)
        chip_w = conf_w + 8
        chip_x = col_x + lead_col_w - src_w - 6 - chip_w
        src_x = col_x + lead_col_w - src_w

        draw.rounded_rectangle([chip_x, ly, chip_x + chip_w, ly + 13], radius=3, fill=DEEP_SLATE)
        draw.text((chip_x + 4, ly + 2), conf_str, font=f_chip, fill=(255, 255, 255))
        draw.text((src_x, ly + 1), src_str, font=f_source, fill=BODY_COLOR)

        ly += 18

        # Headline (up to 2 lines)
        head_lines = wrap_text(draw, lead["headline"], f_lead_head, lead_col_w)
        for hl in head_lines[:2]:
            draw.text((col_x, ly), hl, font=f_lead_head, fill=INK_COLOR)
            ly += 17
        ly += 2

        # Description (up to 3 lines)
        desc_lines = wrap_text(draw, lead["description"], f_lead_desc, lead_col_w)
        for dl in desc_lines[:3]:
            draw.text((col_x, ly), dl, font=f_lead_desc, fill=BODY_COLOR)
            ly += 14
        ly += 3

        # Why line
        why_lines = wrap_text(draw, lead["why"], f_lead_why, lead_col_w)
        for wl in why_lines[:2]:
            draw.text((col_x, ly), wl, font=f_lead_why, fill=MUTED_RED)
            ly += 13

    y = lead_y_start + 224
    draw.line([(cx_min, y), (cx_max, y)], fill=RULE_COLOR, width=1)
    y += 7

    # 6. Tiles grid (5 columns × 2 rows, stories 4–13)
    tile_cols = 5
    tile_gutter = 10
    tile_w = 184
    tile_panel_h = 52
    tile_y_start = y

    for idx, tile in enumerate(TILES_DATA):
        r_i = idx // tile_cols
        c_i = idx % tile_cols
        col_x = cx_min + c_i * (tile_w + tile_gutter)
        row_y = tile_y_start + r_i * 162
        c_color = CONTINENT_COLORS.get(tile["continent"], INK_COLOR)

        # Asset panel
        asset_path = ASSETS_DIR / tile["asset"]
        if asset_path.exists():
            try:
                im_asset = Image.open(asset_path).convert("RGB")
                iw, ih = im_asset.size
                target_aspect = tile_w / tile_panel_h
                curr_aspect = iw / ih
                if curr_aspect > target_aspect:
                    new_w = int(ih * target_aspect)
                    offset_x = (iw - new_w) // 2
                    im_asset = im_asset.crop((offset_x, 0, offset_x + new_w, ih))
                else:
                    new_h = int(iw / target_aspect)
                    offset_y = (ih - new_h) // 2
                    im_asset = im_asset.crop((0, offset_y, iw, offset_y + new_h))
                im_asset = im_asset.resize((tile_w, tile_panel_h), Image.Resampling.LANCZOS)
                img.paste(im_asset, (int(col_x), int(row_y)))
            except Exception:
                draw.rectangle([col_x, row_y, col_x + tile_w, row_y + tile_panel_h], fill=(200, 200, 200))
        else:
            draw.rectangle([col_x, row_y, col_x + tile_w, row_y + tile_panel_h], fill=(200, 200, 200))

        # Bottom ribbon
        rib_h = 14
        rib_y = row_y + tile_panel_h - rib_h
        dark_c = (max(0, c_color[0]-40), max(0, c_color[1]-40), max(0, c_color[2]-40))
        draw.rectangle([col_x, rib_y, col_x + tile_w, row_y + tile_panel_h], fill=dark_c)
        rib_text = tile["ribbon"]
        rib_w = draw.textlength(rib_text, font=f_tile_ribbon)
        draw.text((col_x + (tile_w - rib_w)/2, rib_y + 2), rib_text, font=f_tile_ribbon, fill=(255, 255, 255))
        draw.rectangle([col_x, row_y, col_x + tile_w, row_y + tile_panel_h], outline=RULE_COLOR, width=1)

        ty = row_y + tile_panel_h + 4

        # Tag line
        circle_r = 4.5
        circle_center = (col_x + circle_r + 2, ty + 5)
        draw.ellipse([circle_center[0]-circle_r, circle_center[1]-circle_r, circle_center[0]+circle_r, circle_center[1]+circle_r], fill=c_color)
        draw.text((circle_center[0]-2, circle_center[1]-4.5), str(tile["id"]), font=f_chip, fill=(255, 255, 255))

        tag_x = circle_center[0] + circle_r + 4
        draw.text((tag_x, ty), tile["tag"], font=f_tile_why, fill=c_color)

        conf_str = tile["confidence"]
        conf_w = draw.textlength(conf_str, font=f_chip)
        chip_w = conf_w + 6
        chip_x = col_x + tile_w - chip_w
        draw.rounded_rectangle([chip_x, ty, chip_x + chip_w, ty + 11], radius=2, fill=DEEP_SLATE)
        draw.text((chip_x + 3, ty + 1), conf_str, font=f_chip, fill=(255, 255, 255))

        ty += 14

        # Headline
        head_lines = wrap_text(draw, tile["headline"], f_tile_head, tile_w)
        for hl in head_lines[:2]:
            draw.text((col_x, ty), hl, font=f_tile_head, fill=INK_COLOR)
            ty += 13
        ty += 1

        # Description
        desc_lines = wrap_text(draw, tile["description"], f_tile_desc, tile_w)
        for dl in desc_lines[:3]:
            draw.text((col_x, ty), dl, font=f_tile_desc, fill=BODY_COLOR)
            ty += 10.5
        ty += 2

        # Why line
        why_lines = wrap_text(draw, tile["why"], f_tile_why, tile_w)
        for wl in why_lines[:2]:
            draw.text((col_x, ty), wl, font=f_tile_why, fill=MUTED_RED)
            ty += 10.5

    y = tile_y_start + 328
    draw.line([(cx_min, y), (cx_max, y)], fill=RULE_COLOR, width=1)
    y += 5

    # 7. Bottom band — dynamic vertical flow
    band_y = y
    draw.text((cx_min, band_y), "WHERE IT HAPPENED", font=f_section_head, fill=MUTED_RED)
    also_x = cx_min + 264 + 16  # 32 + 264 + 16 = 312
    draw.text((also_x, band_y), "ALSO ON THURSDAY 26 NOVEMBER", font=f_section_head, fill=MUTED_RED)

    # --- Map block ---
    map_x = cx_min
    map_w = 264
    my = band_y + 15
    m_box_w = map_w
    m_box_h = 118
    draw.rectangle([map_x, my, map_x + m_box_w, my + m_box_h], fill=(206, 223, 233), outline=RULE_COLOR, width=1) # water #CEDFE9

    def l_xy(lon, lat):
        px = map_x + (lon + 180.0) / 360.0 * m_box_w
        py = my + (83.0 - lat) / 140.0 * m_box_h
        return px, py

    land_color = (239, 227, 192) # #EFE3C0
    water_cut_color = (206, 223, 233)

    # Draw WORLD_LAND polygons
    for poly in WORLD_LAND:
        pts = [l_xy(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=land_color)

    # Draw WORLD_WATER_CUTS polygons
    for poly in WORLD_WATER_CUTS:
        pts = [l_xy(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=water_cut_color)

    # Draw dots for ALL ALSO items (14–48)
    for item in ALSO_DATA:
        lon, lat = item["lonlat"]
        dx, dy = l_xy(lon, lat)
        c_color = CONTINENT_COLORS.get(item["continent"], INK_COLOR)
        draw.ellipse([dx-2.5, dy-2.5, dx+2.5, dy+2.5], fill=c_color)

    # Draw numbered pins for stories 1–13
    all_stories = LEADS_DATA + TILES_DATA
    for st in all_stories:
        lon, lat = st["lonlat"]
        px, py = l_xy(lon, lat)
        c_color = CONTINENT_COLORS.get(st["continent"], INK_COLOR)
        pr = 6
        draw.ellipse([px-pr, py-pr, px+pr, py+pr], fill=c_color, outline=(255, 255, 255), width=1)
        num_str = str(st["id"])
        bbox = draw.textbbox((0, 0), num_str, font=f_pin_num)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        tx = px - tw / 2 - bbox[0]
        ty = py - th / 2 - bbox[1]
        draw.text((tx, ty), num_str, font=f_pin_num, fill=(255, 255, 255))

    my += m_box_h + 3
    draw.text((map_x, my), "Pins: stories 1–13 · dots: 14–48", font=f_lead_why, fill=BODY_COLOR)
    my += 12

    # Legend under caption, TWO rows
    row1_items = [
        ("AMERICAS", "Americas"),
        ("EUROPE", "Europe"),
        ("ME", "Middle East"),
    ]
    row2_items = [
        ("ASIA", "Asia"),
        ("AFRICA", "Africa"),
        ("OCEANIA", "Oceania"),
        ("GSPACE", "Global & space"),
    ]

    def draw_legend_row(start_x, start_y, items):
        cx = start_x
        for continent_key, label in items:
            color = CONTINENT_COLORS[continent_key]
            dot_r = 3
            draw.ellipse([cx, start_y + 1, cx + dot_r * 2, start_y + 1 + dot_r * 2], fill=color)
            cx += dot_r * 2 + 4
            draw.text((cx, start_y), label, font=f_lead_why, fill=BODY_COLOR)
            cx += draw.textlength(label, font=f_lead_why) + 6

    leg_y = my
    draw_legend_row(map_x, leg_y, row1_items)
    leg_y += 10
    draw_legend_row(map_x, leg_y, row2_items)
    map_column_end = leg_y + 11  # bottom of row 2


    # --- ALSO block (right) ---
    also_w = cx_max - also_x  # 992 - 312 = 680
    col_w2 = (also_w - 12) / 2  # (680 - 12) / 2 = 334
    left_items = [item for item in ALSO_DATA if 14 <= item["id"] <= 30]
    right_items = [item for item in ALSO_DATA if 31 <= item["id"] <= 48]

    def draw_also_column(items, start_x, start_y):
        cur_y = start_y
        for item in items:
            c_color = CONTINENT_COLORS.get(item["continent"], INK_COLOR)
            # number badge: circle radius 6 (diameter 12) top at cur_y, centre at (start_x + 6, cur_y + 6)
            cr = 6
            cx = start_x + cr
            cy = cur_y + cr
            draw.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=c_color)
            num_str = str(item["id"])
            bbox = draw.textbbox((0, 0), num_str, font=f_also_num)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            tx = cx - tw / 2 - bbox[0]
            ty = cy - th / 2 - bbox[1]
            draw.text((tx, ty), num_str, font=f_also_num, fill=(255, 255, 255))

            text_x = start_x + 17
            max_w = col_w2 - 17

            prefix = item["prefix"]
            line_body = item["line"]
            full_str = f"{prefix} {line_body}"
            lines = wrap_text(draw, full_str, f_also_text, max_w)

            for l_idx, l_text in enumerate(lines[:2]):
                if l_idx == 0 and prefix in l_text:
                    parts = l_text.split(prefix, 1)
                    draw.text((text_x, cur_y), prefix, font=f_also_prefix, fill=INK_COLOR)
                    pref_w = draw.textlength(prefix + " ", font=f_also_prefix)
                    draw.text((text_x + pref_w, cur_y), parts[1], font=f_also_text, fill=BODY_COLOR)
                else:
                    draw.text((text_x, cur_y), l_text, font=f_also_text, fill=BODY_COLOR)
                cur_y += 8.6
            cur_y += 1.2
        return cur_y

    ay = band_y + 15
    left_end = draw_also_column(left_items, also_x, ay)
    right_end = draw_also_column(right_items, also_x + col_w2 + 12, ay)

    band_end = max(left_end, right_end, map_column_end)

    # Rule after bottom band
    draw.line([(cx_min, band_end + 6), (cx_max, band_end + 6)], fill=RULE_COLOR, width=1)

    # 8. DATE CHECK box
    dc_box_y = band_end + 10
    dc_text = "DATE CHECK — NOT 26 NOVEMBER, SO NOT PICTURED: the Cairo/Giza fuel-tanker fire (25 Nov; Egypt detained the driver on the 26th) · the Pakistani astronaut's Tiangong docking (25 Nov) · the UK energy price-cap announcement (25 Nov). Every story on this page happened or was first reported on Thursday 26 November 2026."
    dc_lines = wrap_text(draw, dc_text, f_datecheck, c_width - 16)
    dc_box_h = (len(dc_lines) * 10.2) + 8
    draw.rectangle([cx_min, dc_box_y, cx_max, dc_box_y + dc_box_h], fill=(240, 234, 218), outline=MUTED_RED, width=1)
    for li, lt in enumerate(dc_lines):
        draw.text((cx_min + 8, dc_box_y + 5 + li * 10.2), lt, font=f_datecheck, fill=INK_COLOR)
    date_check_bottom = dc_box_y + dc_box_h

    # 9. Footer
    footer_y = date_check_bottom + 5
    footer_left = "Every story here happened or was first reported on Thursday 26 November 2026. Contested claims are marked as claims."
    footer_right = "Sources: Reuters, AP, AFP, BBC, Euronews, Yonhap, CNA, France 24, ONS, FIDE, ESA. Original drawings."
    draw.text((cx_min, footer_y), footer_left, font=f_footer, fill=BODY_COLOR)
    fr_w = draw.textlength(footer_right, font=f_footer)
    draw.text((cx_max - fr_w, footer_y), footer_right, font=f_footer, fill=BODY_COLOR)

    print(f"DIAG band_end={band_end} footer_y={footer_y}")

    if footer_y + 12 > 1000:
        print("OVERFLOW")

    # Output path rule handling
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if output_dir:
        out_p = Path(output_dir) / "entry.png"
    else:
        try:
            out_p = Path("/output/entry.png")
            out_p.parent.mkdir(parents=True, exist_ok=True)
            with open(out_p, "wb") as f:
                pass
        except Exception:
            out_p = Path("./output/entry.png")
            out_p.parent.mkdir(parents=True, exist_ok=True)

    out_p.parent.mkdir(parents=True, exist_ok=True)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    if buf.tell() > 950000:
        q_img = img.convert("RGB").quantize(colors=256, method=Image.MEDIANCUT)
        q_img.save(out_p, format="PNG")
    else:
        img.save(out_p, format="PNG")

    print(f"Successfully rendered broadsheet to {out_p}")

if __name__ == "__main__":
    render()
