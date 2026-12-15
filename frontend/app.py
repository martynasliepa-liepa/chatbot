import os
import uuid
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="TechNamai Konsultantas", layout="centered")
st.title("„TechNamai“ konsultantas")
st.caption("**Klauskite apie prekes, kainas, pristatymą ar grąžinimo sąlygas.**")

# Inicializuojame sesija

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Sveiki! Esu „TechNamai“ virtualus asistentas. Kuo galiu padėti renkantis prekes ar atsakant į klausimus apie pristatymą?",
            "sources": [],
            "time": None
        }
    ]

# Šoninė juosta

with st.sidebar:
    st.header("Pokalbio nustatymai")
    st.text(f"Sesijos ID:\n{st.session_state.session_id[:8]}...")
    if st.button("Pradėti naują pokalbį"):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Pokalbis išvalytas. Kuo galiu padėti?",
                "sources": [],
                "time": None
            }
        ]
        st.rerun()

# Ankstesnes žinutes

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("Panaudoti šaltiniai"):
                for src in msg["sources"]:
                    st.write(f"- {src}")
        if msg.get("time"):
            st.caption(f"Sugeneruota per {msg['time']} s")

# Vartotojo įvesties laukas

if prompt := st.chat_input("Įrašykite savo klausimą..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Siunčiame užklausą 

    with st.chat_message("assistant"):
        with st.spinner("Ieškau informacijos..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/chat",
                    json={"session_id": st.session_state.session_id, "message": prompt},
                    timeout=120
                )
                if response.status_code == 200:
                    data = response.json()
                    answer = data["answer"]
                    sources = data["sources"]
                    resp_time = data["response_time_sec"]
                    st.markdown(answer)
                    if sources:
                        with st.expander("Panaudoti šaltiniai"):
                            for src in sources:
                                st.write(f"- {src}")
                    st.caption(f"Sugeneruota per {resp_time} s")
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources,
                        "time": resp_time
                    })
                else:
                    err_detail = response.json().get("detail", "Nežinoma klaida.")
                    st.error(f"Klaida: {err_detail}")
            except requests.exceptions.ConnectionError:
                st.error("Nepavyko prisijungti prie serverio. Patikrinkite, ar jis paleistas.")
            except Exception as e:
                st.error(f"Įvyko nenumatyta klaida: {e}")