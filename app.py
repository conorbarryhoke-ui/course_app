import io
import os
import random
import streamlit as st
from PIL import Image, ImageDraw, ImageFont

st.set_page_config(page_title="Org Name & Logo Generator", layout="wide")
st.title("Organization Name & Logo Generator")
st.caption("Illustrative prototype — runs locally in Python with no API keys or billing.")

# Curated palettes: (primary, secondary, accent, text_on_primary)
PALETTES = [
    ("#0F172A", "#38BDF8", "#F8FAFC", "#FFFFFF"),  # Midnight & Sky
    ("#14532D", "#4ADE80", "#DCFCE7", "#FFFFFF"),  # Forest & Mint
    ("#312E81", "#F472B6", "#E0E7FF", "#FFFFFF"),  # Indigo & Pink
    ("#7C2D12", "#FB923C", "#FFEDD5", "#FFFFFF"),  # Terracotta & Amber
    ("#1E293B", "#FACC15", "#E2E8F0", "#FFFFFF"),  # Slate & Gold
    ("#4C1D95", "#2DD4BF", "#F3E8FF", "#FFFFFF"),  # Violet & Teal
]

PREFIXES = ["Nova", "Apex", "Velo", "Lumen", "Aero", "Terra", "Kinetix", "Veridian", "Pulse", "Strata"]
SUFFIXES = ["Labs", "Dynamics", "Works", "Collective", "Studio", "Foundry", "Nexus", "Group", "Systems", "Co."]
TAGLINE_TEMPLATES = [
    "Reimagining {k1} for a modern world.",
    "Where {k1} meets {k2}.",
    "Next-generation {k1}, built simply.",
    "Smart {k1} solutions for every team.",
    "Crafted around {k1} and {k2}.",
]


def get_font(size: int):
    for path in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "arial.ttf",
    ]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def fit_font(draw: ImageDraw.ImageDraw, text: str, max_width: int, start_size: int = 58):
    size = start_size
    while size > 18:
        font = get_font(size)
        bbox = draw.textbbox((0, 0), text, font=font)
        if (bbox[2] - bbox[0]) <= max_width:
            return font
        size -= 3
    return get_font(18)


def generate_concepts(raw_keywords: str):
    parts = [w.strip().capitalize() for w in raw_keywords.replace(",", " ").split() if w.strip()]
    if not parts:
        parts = ["Horizon", "Craft"]
    k1 = parts[0]
    k2 = parts[1] if len(parts) > 1 else random.choice(PREFIXES)

    name_patterns = [
        f"{k1} {random.choice(SUFFIXES)}",
        f"{random.choice(PREFIXES)} {k1}",
        f"{k1[:4]}{k2[:4].lower()} {random.choice(['Labs', 'Co.', 'HQ'])}",
        f"{k1} & {k2}",
        f"{k2} {random.choice(SUFFIXES)}",
    ]
    # Deduplicate and pick 4
    unique_names = list(dict.fromkeys(name_patterns))[:4]
    palettes = random.sample(PALETTES, k=4)

    concepts = []
    for i, name in enumerate(unique_names):
        tagline = random.choice(TAGLINE_TEMPLATES).format(k1=k1.lower(), k2=k2.lower())
        concepts.append({
            "name": name,
            "tagline": tagline,
            "palette": palettes[i],
            "seed": random.randint(1, 99999),
        })
    return concepts


def render_logo_png(name: str, tagline: str, style: str, palette: tuple, transparent: bool, seed: int) -> bytes:
    rng = random.Random(seed)
    primary, secondary, accent, text_color = palette
    size = 800
    bg = (0, 0, 0, 0) if transparent else accent
    img = Image.new("RGBA", (size, size), bg)
    draw = ImageDraw.Draw(img)

    cx, cy = size // 2, size // 2

    if style == "Modern Emblem / Badge":
        # Outer circle badge + inner ring + geometric emblem
        draw.ellipse([70, 70, 730, 730], fill=primary)
        draw.ellipse([96, 96, 704, 704], outline=secondary, width=8)
        # Top geometric diamond / hexagon mark
        draw.regular_polygon((cx, 250, 72), n_sides=rng.choice([4, 6, 8]), fill=secondary)
        draw.regular_polygon((cx, 250, 36), n_sides=3, fill=primary)

        font = fit_font(draw, name.upper(), max_width=520, start_size=62)
        draw.text((cx, 430), name.upper(), fill=text_color, font=font, anchor="mm")
        draw.line([230, 485, 570, 485], fill=secondary, width=5)

        sub_font = fit_font(draw, tagline[:36], max_width=460, start_size=22)
        draw.text((cx, 530), tagline[:36], fill=accent, font=sub_font, anchor="mm")

    elif style == "Sleek Tech Wordmark":
        # Rounded card with geometric node icon + clean text
        draw.rounded_rectangle([60, 170, 740, 630], radius=55, fill=primary)
        # Abstract 3-shape icon
        draw.ellipse([325, 220, 405, 300], fill=secondary)
        draw.rounded_rectangle([385, 230, 475, 310], radius=20, fill=accent)

        font = fit_font(draw, name, max_width=580, start_size=68)
        draw.text((cx, 415), name, fill=text_color, font=font, anchor="mm")

        sub_font = fit_font(draw, tagline[:42], max_width=540, start_size=24)
        draw.text((cx, 505), tagline[:42], fill=secondary, font=sub_font, anchor="mm")

    elif style == "Vintage Crest":
        # Rounded shield-like badge with double border
        draw.rounded_rectangle([90, 90, 710, 710], radius=120, fill=primary, outline=secondary, width=14)
        draw.rounded_rectangle([120, 120, 680, 680], radius=100, outline=accent, width=4)
        # Decorative stars/dots
        for sx in [270, 400, 530]:
            draw.regular_polygon((sx, 225, 18), n_sides=5, fill=secondary)

        font = fit_font(draw, name.upper(), max_width=490, start_size=58)
        draw.text((cx, 395), name.upper(), fill=text_color, font=font, anchor="mm")
        draw.line([200, 465, 600, 465], fill=secondary, width=4)

        sub_font = fit_font(draw, "EST. 2026", max_width=300, start_size=26)
        draw.text((cx, 520), "EST. 2026", fill=accent, font=sub_font, anchor="mm")

    else:  # Playful Geometric Mark
        # Overlapping colorful shapes + bold pill banner
        draw.ellipse([130, 120, 470, 460], fill=secondary)
        draw.regular_polygon((490, 290, 175), n_sides=rng.choice([5, 6]), fill=primary)
        draw.rounded_rectangle([80, 355, 720, 565], radius=60, fill=primary, outline=accent, width=8)

        font = fit_font(draw, name, max_width=560, start_size=64)
        draw.text((cx, 440), name, fill=text_color, font=font, anchor="mm")

        sub_font = fit_font(draw, tagline[:38], max_width=500, start_size=22)
        draw.text((cx, 515), tagline[:38], fill=secondary, font=sub_font, anchor="mm")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


# --- UI Controls ---
col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    keywords = st.text_input("Keywords", placeholder="e.g., ocean, robotics, research")
with col2:
    style = st.selectbox(
        "Logo Style",
        ["Modern Emblem / Badge", "Sleek Tech Wordmark", "Vintage Crest", "Playful Geometric Mark"]
    )
with col3:
    transparent_bg = st.checkbox("Transparent PNG", value=True)

if st.button("1. Generate Name Ideas", type="primary"):
    if not keywords.strip():
        st.warning("Enter at least one keyword first.")
    else:
        st.session_state["concepts"] = generate_concepts(keywords)
        st.session_state["logos"] = {}

# --- Display Results ---
if "concepts" in st.session_state:
    st.subheader("2. Pick a name to generate its graphic logo")
    cols = st.columns(len(st.session_state["concepts"]))

    for idx, concept in enumerate(st.session_state["concepts"]):
        with cols[idx]:
            custom_name = st.text_input("Name", value=concept["name"], key=f"name_{idx}")
            st.caption(concept["tagline"])

            if st.button("Generate Logo", key=f"btn_{idx}"):
                st.session_state["logos"][idx] = render_logo_png(
                    name=custom_name,
                    tagline=concept["tagline"],
                    style=style,
                    palette=concept["palette"],
                    transparent=transparent_bg,
                    seed=concept["seed"] + random.randint(0, 50),
                )

            if idx in st.session_state.get("logos", {}):
                png_bytes = st.session_state["logos"][idx]
                st.image(png_bytes)
                st.download_button(
                    label="Download PNG",
                    data=png_bytes,
                    file_name=f"{custom_name.lower().replace(' ', '_')}_logo.png",
                    mime="image/png",
                    key=f"dl_{idx}",
                )
