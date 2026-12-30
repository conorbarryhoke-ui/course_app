import os
import base64
import streamlit as st
from pydantic import BaseModel
from google import genai

st.set_page_config(page_title="Org Name & Logo Generator", layout="wide")
st.title("Internal Brand & Logo Generator")

# Reads from Streamlit Secrets in production, or local env var
api_key = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY"))
client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})

class BrandConcept(BaseModel):
    name: str
    tagline: str
    logo_prompt: str

class BrandList(BaseModel):
    concepts: list[BrandConcept]

# --- 1. Inputs ---
col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    keywords = st.text_input("Keywords", placeholder="e.g., ocean, robotics, research")
with col2:
    style = st.selectbox(
        "Logo Style",
        ["Modern Emblem / Badge", "Sleek Tech Wordmark", "Vintage Crest", "Playful Mascot Logo"]
    )
with col3:
    transparent_bg = st.checkbox("Transparent PNG", value=True)

# --- 2. Generate Names (Gemini Helium) ---
if st.button("1. Generate Name Ideas", type="primary") and keywords:
    with st.spinner("Brainstorming organization names..."):
        prompt = (
            f"You are a brand strategist. Given these keywords: '{keywords}' and logo style: '{style}', "
            "generate 4 distinct organization name concepts. Keep names 2-3 words max and easy to spell. "
            "For each concept, write a vivid graphic design 'logo_prompt' for an image model that explicitly "
            "puts the exact organization name in quotes, describes the icon/badge artwork, typography style, "
            "and color palette, and specifies a clean centered logo composition."
        )
        interaction = client.interactions.create(
            model="gemini-helium",
            input=prompt,
            response_format={
                "type": "text",
                "mime_type": "application/json",
                "schema": BrandList.model_json_schema(),
            },
            generation_config={"thinking_level": "minimal"},
        )
        parsed = BrandList.model_validate_json(interaction.output_text)
        st.session_state["concepts"] = [c.model_dump() for c in parsed.concepts]
        st.session_state["logos"] = {}

# --- 3. Pick a Name & Generate Stylized PNG (Nano Banana 3) ---
if "concepts" in st.session_state:
    st.subheader("2. Pick a name to generate its logo")
    cols = st.columns(len(st.session_state["concepts"]))

    for idx, concept in enumerate(st.session_state["concepts"]):
        with cols[idx]:
            st.markdown(f"### {concept['name']}")
            st.caption(concept["tagline"])

            custom_prompt = st.text_area(
                "Art prompt",
                value=concept["logo_prompt"],
                height=110,
                key=f"prompt_{idx}"
            )

            if st.button("Generate Logo", key=f"btn_{idx}"):
                with st.spinner("Rendering logo..."):
                    bg_mode = "transparent" if transparent_bg else "opaque"
                    img_res = client.interactions.create(
                        model="gemini-nano-banana-3",
                        input=(
                            f"Professional vector-style graphic logo design, centered, crisp silhouette edges, "
                            f"no drop shadow. {custom_prompt}"
                        ),
                        response_format={
                            "type": "image",
                            "background": bg_mode,
                            "mime_type": "image/png",
                            "aspect_ratio": "1:1",
                            "image_size": "1K",
                        },
                    )
                    st.session_state["logos"][idx] = base64.b64decode(img_res.output_image.data)

            # Display & Download PNG
            if idx in st.session_state.get("logos", {}):
                img_bytes = st.session_state["logos"][idx]
                st.image(img_bytes, use_container_width=True)
                st.download_button(
                    label="Download PNG",
                    data=img_bytes,
                    file_name=f"{concept['name'].lower().replace(' ', '_')}_logo.png",
                    mime="image/png",
                    key=f"dl_{idx}"
                )
