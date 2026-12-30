import os
import json
import base64
import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="Org Name & Logo Generator", layout="wide")
st.title("Internal Brand & Logo Generator")

# Reads from Streamlit Secrets in production, or local env var
client = OpenAI(api_key=st.secrets.get("OPENAI_API_KEY", os.getenv("OPENAI_API_KEY")))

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

# --- 2. Generate Names (LLM) ---
if st.button("1. Generate Name Ideas", type="primary") and keywords:
    with st.spinner("Brainstorming organization names..."):
        system_msg = (
            "You are a brand strategist. Given keywords and a logo style, return strictly valid JSON "
            "with a key 'concepts' containing a list of 4 objects. Each object must have: "
            "'name' (2-3 words max, easy to spell), 'tagline' (short), and 'logo_prompt' "
            "(a vivid graphic design prompt for an image model that explicitly puts the exact "
            "organization name in quotes, describes the icon/badge artwork, typography style, and "
            "color palette, and specifies a clean centered logo composition)."
        )
        res = client.chat.completions.create(
            model="gpt-6.1-terra",
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": f"Keywords: {keywords}\nLogo Style: {style}"}
            ]
        )
        st.session_state["concepts"] = json.loads(res.choices[0].message.content)["concepts"]
        st.session_state["logos"] = {}

# --- 3. Pick a Name & Generate Stylized PNG ---
if "concepts" in st.session_state:
    st.subheader("2. Pick a name to generate its logo")
    cols = st.columns(len(st.session_state["concepts"]))

    for idx, concept in enumerate(st.session_state["concepts"]):
        with cols[idx]:
            st.markdown(f"### {concept['name']}")
            st.caption(concept["tagline"])

            # Let user tweak the prompt or spelling if needed
            custom_prompt = st.text_area(
                "Art prompt",
                value=concept["logo_prompt"],
                height=110,
                key=f"prompt_{idx}"
            )

            if st.button("Generate Logo", key=f"btn_{idx}"):
                with st.spinner("Rendering logo..."):
                    bg_mode = "transparent" if transparent_bg else "opaque"
                    img = client.images.generate(
                        model="gpt-image-2.6-flare",
                        prompt=f"Professional vector-style graphic logo design, centered, crisp edges. {custom_prompt}",
                        size="1024x1024",
                        quality="medium",
                        background=bg_mode,
                        output_format="png"
                    )
                    st.session_state["logos"][idx] = base64.b64decode(img.data[0].b64_json)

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
