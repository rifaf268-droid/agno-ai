import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="AI Food Assistant", page_icon="🍽️", layout="wide")

st.title("🍽️ AI Food & Cafe Assistant")
st.write("Find delicious foods and great cafes!")

# -------- Session State --------
if "username" not in st.session_state:
    st.session_state.username = None

if "messages" not in st.session_state:
    st.session_state.messages = []


# -------- Sidebar --------
with st.sidebar:
    st.header("👤 User")

    if st.session_state.username is None:

        option = st.radio("Choose", ["Login", "Register"])

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if option == "Register":
            if st.button("Register"):
                data = {"username": username, "password": password}
                r = requests.post(f"{API_URL}/register", json=data)

                if r.status_code == 200:
                    st.success("Registered successfully!")
                    st.session_state.username = username
                else:
                    st.error(r.json()["detail"])

        else:
            if st.button("Login"):
                st.session_state.username = username
                st.success("Logged in!")

    else:
        st.success(f"Logged in as {st.session_state.username}")

        if st.button("Logout"):
            st.session_state.username = None
            st.session_state.messages = []
            st.rerun()


# -------- Chat Interface --------

if st.session_state.username:

    st.subheader("💬 Chat with AI")

    # display chat history
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.chat_message("user").write(msg["content"])
        else:
            st.chat_message("assistant").write(msg["content"])


    user_input = st.chat_input("Ask about food or cafes...")

    if user_input:

        # show user message
        st.chat_message("user").write(user_input)

        st.session_state.messages.append(
            {"role": "user", "content": user_input}
        )

        # send request to backend
        payload = {"message": user_input}

        response = requests.post(
            f"{API_URL}/{st.session_state.username}/chat",
            json=payload
        )

        if response.status_code == 200:

            ai_reply = response.json()["response"]

            st.chat_message("assistant").write(ai_reply)

            st.session_state.messages.append(
                {"role": "assistant", "content": ai_reply}
            )

        else:
            st.error("Error communicating with server")

else:
    st.info("Please login or register to start chatting.")