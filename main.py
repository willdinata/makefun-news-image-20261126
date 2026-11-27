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
        "line": "EU summit ends after 12 hours with no deal on the €1.6tn budget or the €45bn Kyiv loan. (Reuters)", "lonlat": (4.35, 50.85)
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
    }
]

def render():
    img = Image.new("RGB", (CANVAS_SIZE, CANVAS_SIZE), SURROUND_COLOR)
    draw = ImageDraw.Draw(img)

    # Sheet background with rounded corners and drop shadow offset
    # Sheet rect: (12, 12, 1012, 1012), radius ~14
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
    f_date_head = get_font(FONT_SERIF_BOLD, 38)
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
    f_datecheck = get_font(FONT_SERIF_REG, 9)
    f_footer = get_font(FONT_SERIF_REG, 8.5)

    # 1. Masthead line
    y = 32
    draw.text((cx_min, y), "THE WORLD'S NEWS IN ONE PICTURE", font=f_masthead, fill=MUTED_RED)
    right_text = "29 STORIES · 6 CONTINENTS · ALL FROM THURSDAY"
    right_w = draw.textlength(right_text, font=f_masthead)
    draw.text((cx_max - right_w, y), right_text, font=f_masthead, fill=INK_COLOR)
    y += 20

    # 2. Date headline
    draw.text((cx_min, y), "Thursday 26 November 2026", font=f_date_head, fill=INK_COLOR)
    y += 46

    # Rules pairing (thick + thin)
    draw.line([(cx_min, y), (cx_max, y)], fill=INK_COLOR, width=3)
    y += 4
    draw.line([(cx_min, y), (cx_max, y)], fill=RULE_COLOR, width=1)
    y += 8

    # 3. Stat strip
    stat_box_h = 24
    draw.rectangle([cx_min, y, cx_max, y + stat_box_h], fill=INK_COLOR)
    stat_text = "≈1M US HOMES WITHOUT POWER · 12,021 EBOLA CASES IN DR CONGO · €1.6TN EU BUDGET UNDECIDED · ~100,000 T OF GRAIN ON STRUCK SHIPS · 15–25% US TARIFFS PROPOSED ON 14 ECONOMIES"
    stat_size = 10
    while stat_size > 6 and draw.textlength(stat_text, font=get_font(FONT_SANS_BOLD, stat_size)) > 936:
        stat_size -= 0.5
    f_stat_fit = get_font(FONT_SANS_BOLD, stat_size)
    stat_w = draw.textlength(stat_text, font=f_stat_fit)
    stat_x = cx_min + (c_width - stat_w) / 2
    draw.text((stat_x, y + 7), stat_text, font=f_stat_fit, fill=SHEET_COLOR)
    y += stat_box_h + 6

    # 4. Timeline ribbon
    time_box_h = 20
    draw.rectangle([cx_min, y, cx_max, y + time_box_h], fill=DEEP_SLATE)
    time_text = "THURSDAY AS IT UNFOLDED — SEOUL HIKES RATES → KYIV & ODESA STRUCK → DRONE DEBRIS KILLS TWO IN KUWAIT → BRUSSELS DEADLOCKED → NOR'EASTER PEAKS OVER THE US EAST"
    time_size = 9.5
    while time_size > 6 and draw.textlength(time_text, font=get_font(FONT_SANS_BOLD, time_size)) > 936:
        time_size -= 0.5
    f_time_fit = get_font(FONT_SANS_BOLD, time_size)
    time_w = draw.textlength(time_text, font=f_time_fit)
    time_x = cx_min + (c_width - time_w) / 2
    draw.text((time_x, y + 5), time_text, font=f_time_fit, fill=SHEET_COLOR)
    y += time_box_h + 10

    # 5. Leads row (3 columns, width 310, gutter 14)
    lead_col_w = 310
    lead_gutter = 14
    lead_panel_h = 105
    lead_y_start = y

    for i, lead in enumerate(LEADS_DATA):
        col_x = cx_min + i * (lead_col_w + lead_gutter)
        c_color = CONTINENT_COLORS.get(lead["continent"], INK_COLOR)

        # Asset image panel
        asset_path = ASSETS_DIR / lead["asset"]
        if asset_path.exists():
            try:
                im_asset = Image.open(asset_path).convert("RGB")
                # Crop-fill to lead_col_w x lead_panel_h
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
        # darkened continent color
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

        # Right side: confidence chip + source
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

    y = lead_y_start + 235
    draw.line([(cx_min, y), (cx_max, y)], fill=RULE_COLOR, width=1)
    y += 8

    # 6. Tiles grid (5 columns × 2 rows, stories 4–13)
    tile_cols = 5
    tile_gutter = 10
    tile_w = 184
    tile_panel_h = 56
    tile_y_start = y

    for idx, tile in enumerate(TILES_DATA):
        r_i = idx // tile_cols
        c_i = idx % tile_cols
        col_x = cx_min + c_i * (tile_w + tile_gutter)
        row_y = tile_y_start + r_i * 185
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
        # truncate tag if needed
        draw.text((tag_x, ty), tile["tag"], font=f_tile_why, fill=c_color)

        # confidence & source right aligned or compact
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
            ty += 11
        ty += 2

        # Why line
        why_lines = wrap_text(draw, tile["why"], f_tile_why, tile_w)
        for wl in why_lines[:2]:
            draw.text((col_x, ty), wl, font=f_tile_why, fill=MUTED_RED)
            ty += 11

    y = tile_y_start + 376
    draw.line([(cx_min, y), (cx_max, y)], fill=RULE_COLOR, width=1)
    y += 6

    # 7. Bottom band: Map block (left) & ALSO block (right)
    map_w = 280
    map_x = cx_min
    also_x = map_x + map_w + 20
    also_w = cx_max - also_x

    # --- Map block ---
    draw.text((map_x, y), "WHERE IT HAPPENED", font=f_section_head, fill=MUTED_RED)
    my = y + 15
    m_box_w = map_w
    m_box_h = 135
    draw.rectangle([map_x, my, map_x + m_box_w, my + m_box_h], fill=(206, 223, 233), outline=RULE_COLOR, width=1) # water #CEDFE9

    # Draw coarse land masses on map
    # Equirectangular: x = map_x + (lon + 180)/360 * w, y = my + (90 - lat)/180 * h
    def l_xy(lon, lat):
        px = map_x + (lon + 180.0) / 360.0 * m_box_w
        py = my + (90.0 - lat) / 180.0 * m_box_h
        return int(px), int(py)

    land_color = (239, 227, 192) # #EFE3C0
    # North America
    na_poly = [l_xy(-165, 70), l_xy(-50, 70), l_xy(-60, 15), l_xy(-120, 15), l_xy(-150, 60)]
    draw.polygon(na_poly, fill=land_color)
    # South America
    sa_poly = [l_xy(-80, 12), l_xy(-35, 12), l_xy(-35, -55), l_xy(-75, -55)]
    draw.polygon(sa_poly, fill=land_color)
    # Eurasia
    eu_poly = [l_xy(-10, 72), l_xy(180, 72), l_xy(180, 10), l_xy(35, 10), l_xy(10, 35), l_xy(-10, 35)]
    draw.polygon(eu_poly, fill=land_color)
    # Africa
    af_poly = [l_xy(-17, 37), l_xy(51, 37), l_xy(40, -35), l_xy(10, -35)]
    draw.polygon(af_poly, fill=land_color)
    # Oceania
    oc_poly = [l_xy(110, -10), l_xy(155, -10), l_xy(178, -45), l_xy(115, -45)]
    draw.polygon(oc_poly, fill=land_color)

    # Draw dots for ALSO items (14–29)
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
        pr = 6.5
        draw.ellipse([px-pr, py-pr, px+pr, py+pr], fill=c_color, outline=(255, 255, 255), width=1)
        num_str = str(st["id"])
        # draw centered number
        draw.text((px - 3, py - 5), num_str, font=f_chip, fill=(255, 255, 255))

    my += m_box_h + 3
    draw.text((map_x, my), "Pins: stories 1–13 · dots: 14–29", font=f_lead_why, fill=BODY_COLOR)
    my += 12
    # Legend
    leg_text1 = "Americas · Europe · Middle East / Asia · Africa · Oceania"
    draw.text((map_x, my), leg_text1, font=f_lead_why, fill=BODY_COLOR)


    # --- ALSO block (right) ---
    draw.text((also_x, y), "ALSO ON THURSDAY 26 NOVEMBER", font=f_section_head, fill=MUTED_RED)
    ay = y + 16

    # 16 items in two columns (14–21 left, 22–29 right)
    col_w2 = (also_w - 12) / 2
    left_items = ALSO_DATA[:8]
    right_items = ALSO_DATA[8:]

    def draw_also_column(items, start_x, start_y):
        cur_y = start_y
        for item in items:
            c_color = CONTINENT_COLORS.get(item["continent"], INK_COLOR)
            # number circle
            cr = 4.5
            draw.ellipse([start_x, cur_y + 1, start_x + cr*2, cur_y + 1 + cr*2], fill=c_color)
            draw.text((start_x + 1.5, cur_y + 1), str(item["id"]), font=f_chip, fill=(255, 255, 255))

            text_x = start_x + 14
            max_w = col_w2 - 14

            prefix = item["prefix"]
            line_body = item["line"]
            full_str = f"{prefix} {line_body}"
            lines = wrap_text(draw, full_str, f_also_text, max_w)

            for l_idx, l_text in enumerate(lines[:2]):
                # draw prefix bold if it's the first line and starts with prefix
                if l_idx == 0 and prefix in l_text:
                    parts = l_text.split(prefix, 1)
                    draw.text((text_x, cur_y), prefix, font=f_also_prefix, fill=INK_COLOR)
                    pref_w = draw.textlength(prefix + " ", font=f_also_prefix)
                    draw.text((text_x + pref_w, cur_y), parts[1], font=f_also_text, fill=BODY_COLOR)
                else:
                    draw.text((text_x, cur_y), l_text, font=f_also_text, fill=BODY_COLOR)
                cur_y += 9
            cur_y += 0 # gap between items

    draw_also_column(left_items, also_x, ay)
    draw_also_column(right_items, also_x + col_w2 + 12, ay)

    y = 938
    draw.line([(cx_min, y), (cx_max, y)], fill=RULE_COLOR, width=1)
    y += 4

    # 8. DATE CHECK box
    draw.rectangle([cx_min, y, cx_max, y + 34], fill=(240, 234, 218), outline=MUTED_RED, width=1)
    dc_text = "DATE CHECK — NOT 26 NOVEMBER, SO NOT PICTURED: the Cairo/Giza fuel-tanker fire (25 Nov; Egypt detained the driver on the 26th) · the Pakistani astronaut's Tiangong docking (25 Nov) · the UK energy price-cap announcement (25 Nov). Every story on this page happened or was first reported on Thursday 26 November 2026."
    dc_lines = wrap_text(draw, dc_text, f_datecheck, c_width - 16)
    for li, lt in enumerate(dc_lines):
        draw.text((cx_min + 8, y + 5 + li * 11), lt, font=f_datecheck, fill=INK_COLOR)
    y += 38

    # 9. Footer
    footer_left = "Every story here happened or was first reported on Thursday 26 November 2026. Contested claims are marked as claims."
    footer_right = "Sources: Reuters, AP, AFP, BBC, Euronews, Yonhap, CNA, France 24, ONS, FIDE. Original drawings."
    draw.text((cx_min, y), footer_left, font=f_footer, fill=BODY_COLOR)
    fr_w = draw.textlength(footer_right, font=f_footer)
    draw.text((cx_max - fr_w, y), footer_right, font=f_footer, fill=BODY_COLOR)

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

    # Check size & quantize if > 950,000 bytes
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
