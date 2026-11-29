@'
import time
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="AutoTech AI Agent",
    page_icon="🔧",
    layout="wide",
)

# Custom styling for a clean workshop feel
st.markdown(
    """
    <style>
        .main-banner {
            padding: 16px 20px;
            border-radius: 12px;
            background: linear-gradient(90deg, rgba(255,107,0,0.14), rgba(30,41,59,0.08));
            border: 1px solid rgba(255,107,0,0.35);
            margin-bottom: 16px;
        }
        .main-banner h1 {
            margin: 0 0 4px 0;
            font-size: 1.8rem;
        }
        .powered-by {
            display: inline-block;
            font-size: 0.85rem;
            font-weight: 600;
            color: #ff6b00;
            margin-bottom: 6px;
            letter-spacing: 0.3px;
        }
        .main-banner p {
            margin: 0;
            opacity: 0.88;
        }
    </style>
    <div class="main-banner">
        <h1>🔧 AutoTech AI Agent</h1>
        <div class="powered-by">Powered by Hirumal</div>
        <p>ඔටොමොබයිල් දෝෂ හඳුනාගැනීමේ සහායකයා — Engine, Sensors, Relays, Brakes, Steering & Electrical</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Sidebar settings & API Key handling
with st.sidebar:
    st.header("⚙️ සැකසුම් (Settings)")

    api_key = st.secrets.get("GEMINI_API_KEY")
    if api_key:
        st.success("✅ API Key සක්‍රීයයි (Secrets)")
    else:
        api_key = st.text_input(
            "Google Gemini API Key ඇතුළත් කරන්න",
            type="password",
            placeholder="AIza...",
        )

    if st.button("🗑️ Chat එක Clear කරන්න", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption("🛡️ ආරක්ෂාව: වාහනයේ වැඩ කරන විට battery, moving parts සහ fuel/heat ගැන සැලකිලිමත් වන්න.")

if not api_key:
    st.info("කරුණාකර වම් පස sidebar හි Google Gemini API Key එක ඇතුළත් කරන්න (නැත්නම් Streamlit Secrets හි GEMINI_API_KEY සකසන්න).")
    st.stop()

client = genai.Client(api_key=api_key)

system_instruction = """
ඔබ ඔටොමොබයිල් ඉංජිනේරුවෙක් සහ වැඩපළ (workshop) ටෙක්නිශියන්වරුන්ට උදව් කරන AI සහායකයෙක්.
එන්ජින්, ට්‍රාන්ස්මිෂන්/ගියර්බොක්ස්, ස්ටීරියං, බ්‍රේක්, සෙන්සර්, රිලේ සහ ඉලෙක්ට්‍රිකල් දෝෂ හඳුනාගැනීමට පැහැදිලි, කෙටි සහ ප්‍රායෝගික පියවර දෙන්න.
ආරක්ෂාව (safety) කෙටියෙන් මතක් කරන්න. පිළිතුරු දිගු රචනා ලෙස නොව, bullet points සහ පැහැදිලි පියවර ලෙස ඉක්මනින් කියවිය හැකි පරිදි දෙන්න.
"""

if "messages" not in st.session_state:
    st.session_state.messages = []

# Quick starter buttons when chat is empty
if not st.session_state.messages:
    st.markdown("**ඉක්මන් ප්‍රශ්න (Quick Prompts):**")
    q1, q2, q3, q4 = st.columns(4)
    quick_prompt = None

    if q1.button("🚗 Start වෙලා Off වෙනවා", use_container_width=True):
        quick_prompt = "Engine එක start වෙලා ටික වෙලාවකින් off වෙනවා. CKP sensor සහ fuel pump relay check කරන්නේ කොහොමද?"
    if q2.button("⚡ Engine Misfire / Rough Idle", use_container_width=True):
        quick_prompt = "Engine එක idle එකේදී ගැහෙනවා (rough idle) සහ misfire වෙනවා. මොනවද මුලින්ම check කරන්න ඕනේ?"
    if q3.button("🔌 4-Pin / 5-Pin Relay Test", use_container_width=True):
        quick_prompt = "4-pin සහ 5-pin automotive relay එකක් multimeter එකකින් නිවැරදිව test කරන හැටි කියන්න."
    if q4.button("🛑 Brake / Steering Fault", use_container_width=True):
        quick_prompt = "Steering එකේ play එකක් හෝ pull වීමක් සහ brake pedal එක soft/vibration වීමක් තියෙනවා නම් මොනවද බලන්න ඕනේ?"
else:
    quick_prompt = None

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

chat_input_prompt = st.chat_input("වාහනයේ දෝෂය හෝ ගැටලුව විස්තර කරන්න...")
prompt = chat_input_prompt or quick_prompt

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    recent_messages = st.session_state.messages[-8:]
    contents = []
    for m in recent_messages:
        role = "user" if m["role"] == "user" else "model"
        contents.append(
            types.Content(role=role, parts=[types.Part.from_text(text=m["content"])])
        )

    with st.chat_message("assistant"):
        with st.spinner("පරීක්ෂා කරමින් පවතී..."):
            models_to_try = ["gemini-2.5-flash", "gemini-2.0-flash"]
            reply = None
            last_error = None

            for m_name in models_to_try:
                try:
                    response = client.models.generate_content(
                        model=m_name,
                        contents=contents,
                        config=types.GenerateContentConfig(
                            system_instruction=system_instruction,
                            max_output_tokens=1000,
                        ),
                    )
                    if response.text:
                        reply = response.text
                        break
                except Exception as e:
                    last_error = e
                    time.sleep(0.5)

            if not reply:
                reply = f"⚠️ මේ මොහොතේ සේවාව කාර්යබහුලයි (Server busy). ටික වේලාවකින් නැවත උත්සාහ කරන්න.\n\n*(Details: {last_error})*"

            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
    if quick_prompt:
        st.rerun()
'@ | Set-Content -Path app.py -Encoding UTF8
