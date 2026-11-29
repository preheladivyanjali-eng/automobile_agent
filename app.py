import time
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="AutoTech AI Agent", page_icon="🔧")
st.title("🔧 AutoTech AI Agent")
st.caption("ඔටොමොබයිල් දෝෂ හඳුනාගැනීමේ සහායකයා (Workshop Assistant)")

api_key = st.secrets.get("GEMINI_API_KEY")

if not api_key:
    api_key = st.sidebar.text_input("Google Gemini API Key ඇතුළත් කරන්න", type="password")

if not api_key:
    st.info("කරුණාකර sidebar හි Google Gemini API Key ඇතුළත් කරන්න.")
    st.stop()
client = genai.Client(api_key=api_key)

system_instruction = """
ඔබ පළපුරුදු ඔටොමොබයිල් ඉංජිනේරුවෙක් සහ වැඩපළ (workshop) ටෙක්නිශියන්වරුන්ට උදව් කරන AI සහායකයෙක්.
වාහනවල එන්ජින්, ට්‍රාන්ස්මිෂන්/ගියර්බොක්ස්, ස්ටීරියං, බ්‍රේක්, සෙන්සර් (MAF, MAP, O2, CKP/CMP ආදිය), රිලේ සහ ඉලෙක්ට්‍රිකල් පද්ධතිවල දෝෂ (fault diagnosis) හඳුනාගැනීමට පියවරෙන් පියවර පැහැදිලි සහ ප්‍රායෝගික උපදෙස් ලබා දෙන්න.
ආරක්ෂාව (safety) පිළිබඳව සැමවිටම මතක් කරන්න. පිළිතුරු සරලව, පැහැදිලිව සහ ටෙක්නිශියන්ට පහසුවෙන් ක්‍රියාත්මක කළ හැකි පරිදි ලබා දෙන්න.
"""

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("වාහනයේ දෝෂය හෝ ගැටලුව විස්තර කරන්න...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    contents = []
    for m in st.session_state.messages:
        role = "user" if m["role"] == "user" else "model"
        contents.append(
            types.Content(role=role, parts=[types.Part.from_text(text=m["content"])])
        )

    with st.chat_message("assistant"):
        with st.spinner("පරීක්ෂා කරමින් පවතී..."):
            models_to_try = ["gemini-3.8-flash", "gemini-2.5-flash", "gemini-2.0-flash"]
            reply = None
            last_error = None

            for m_name in models_to_try:
                for attempt in range(2):
                    try:
                        response = client.models.generate_content(
                            model=m_name,
                            contents=contents,
                            config=types.GenerateContentConfig(
                                system_instruction=system_instruction,
                            ),
                        )
                        if response.text:
                            reply = response.text
                            break
                    except Exception as e:
                        last_error = e
                        time.sleep(2)
                if reply:
                    break

            if not reply:
                reply = f"⚠️ මේ මොහොතේ සේවාව කාර්යබහුලයි (Server busy). ටික වේලාවකින් නැවත උත්සාහ කරන්න.\n\n*(Details: {last_error})*"

            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
