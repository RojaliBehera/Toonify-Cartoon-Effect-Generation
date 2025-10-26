import streamlit as st
import requests
import base64
import cv2
import numpy as np
import io

# Effects are imported from processing.py
from processing import (
    cartoonify,
    sketch_style,
    pencil_color,
    watercolor_effect,
    pop_art,
    vintage_sepia,
    detail_enhance,
    invert_effect,
    thermal_effect,
    color_splash_effect,
    comic_book_effect,
    detail_cartoon_effect
)

API_URL = "http://127.0.0.1:5000"  # Your Flask backend URL

# ----------------- Session State Initialization -----------------
if "token" not in st.session_state:
    st.session_state["token"] = None
if "user_name" not in st.session_state:
    st.session_state["user_name"] = None

# ----------------- API Communication Functions -----------------
def register_user(name, email, password):
    payload = {"name": name, "email": email, "password": password}
    try:
        response = requests.post(f"{API_URL}/register", json=payload)
        return response.json(), response.status_code
    except requests.exceptions.ConnectionError:
        return {"error": "Connection Error: Could not connect to the server."}, 503

def login_user(email, password):
    payload = {"email": email, "password": password}
    try:
        response = requests.post(f"{API_URL}/login", json=payload)
        return response.json(), response.status_code
    except requests.exceptions.ConnectionError:
        return {"error": "Connection Error: Could not connect to the server."}, 503

def get_profile(token):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{API_URL}/profile", headers=headers)
        return response.json(), response.status_code
    except requests.exceptions.ConnectionError:
        return {"error": "Connection Error: Could not connect to the server."}, 503

# ----------------- UI & Helper Functions -----------------
def set_background_local(image_path):
    try:
        with open(image_path, "rb") as f:
            data = f.read()
        b64 = base64.b64encode(data).decode()
        ext = image_path.split(".")[-1]
        css = f"""
        <style>
        .stApp {{
            background-image: url("data:image/{ext};base64,{b64}");
            background-size: cover;
        }}
        [data-testid="stHeader"] {{
            background-color: rgba(0,0,0,0);
        }}
        </style>
        """
        st.markdown(css, unsafe_allow_html=True)
    except FileNotFoundError:
        st.warning(f"Background image '{image_path}' not found.")

# ----------------- PAGE 1: LOGIN / REGISTER -----------------
def login_register_page():
    st.title("🎨 Welcome to Toonify")
    menu = ["Login", "Register"]
    choice = st.selectbox("Menu", menu)

    if choice == "Register":
        st.subheader("Create a New Account")
        with st.form("RegisterForm"):
            name = st.text_input("Full Name")
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Register")
            if submitted:
                if name and email and password:
                    result, status = register_user(name, email, password)
                    if status == 201:
                        st.success("✅ Registration successful! Please log in.")
                    else:
                        st.error(result.get("error", "Registration failed"))
                else:
                    st.warning("⚠ Please fill all fields")

    elif choice == "Login":
        st.subheader("Login to Your Account")
        with st.form("LoginForm"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login")
            if submitted:
                if email and password:
                    result, status = login_user(email, password)
                    if status == 200:
                        st.session_state["token"] = result["token"]
                        profile, _ = get_profile(st.session_state["token"])
                        st.session_state["user_name"] = profile.get("name", "User")
                        st.rerun()
                    else:
                        st.error(result.get("error", "Login failed"))
                else:
                    st.warning("⚠ Please enter both email and password")

# ----------------- PAGE 2: MAIN DASHBOARD -----------------
def main_dashboard():
    st.sidebar.title(f"Welcome, {st.session_state.user_name}!")
    if st.sidebar.button("Logout"):
        st.session_state["token"] = None
        st.session_state["user_name"] = None
        st.rerun()

    st.title("🎨 Toonify Dashboard")
    st.write("Upload an image and transform it with a variety of artistic effects!")

    uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "png", "jpeg"])

    if uploaded_file is not None:
        file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

        col1, col2 = st.columns(2)
        with col1:
            st.image(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), caption="Original Image", use_container_width=True)

        effects_map = {
            "Detail Cartoon": detail_cartoon_effect,
            "Classic Cartoon": cartoonify,
            "Comic Book Style": comic_book_effect,
            "Pencil Color": pencil_color,
            "Black & White Sketch": sketch_style,
            "Watercolor": watercolor_effect,
            "Pop Art": pop_art,
            "Vintage Sepia": vintage_sepia,
            "Detail Enhance": detail_enhance,
            "Invert Colors": invert_effect,
            "Thermal Effect": thermal_effect,
            "Color Splash (Red)": lambda img_param: color_splash_effect(img_param, 'red'),
            "Color Splash (Blue)": lambda img_param: color_splash_effect(img_param, 'blue'),
            "Color Splash (Green)": lambda img_param: color_splash_effect(img_param, 'green'),
        }

        style = st.selectbox("🎨 Choose an artistic effect", list(effects_map.keys()))

        if effects_map[style] is not None:
            output = effects_map[style](img)

            with col2:
                st.image(cv2.cvtColor(output, cv2.COLOR_BGR2RGB), caption=f"Result - {style}", use_container_width=True)

            success, buffer = cv2.imencode(".png", output)
            if success:
                st.download_button(
                    label="⬇ Download Processed Image",
                    data=io.BytesIO(buffer),
                    file_name=f"processed_{style.lower().replace(' ', '_')}.png",
                    mime="image/png"
                )
        else:
            with col2:
                st.info("Please select an effect from the list.")

# ----------------- Main App Logic -----------------
def main():
    st.set_page_config(page_title="Toonify", page_icon="🎨", layout="centered")
    set_background_local("background.jpg")

    if st.session_state.get("token") is None:
        login_register_page()
    else:
        main_dashboard()

if __name__ == "__main__":
    main()

