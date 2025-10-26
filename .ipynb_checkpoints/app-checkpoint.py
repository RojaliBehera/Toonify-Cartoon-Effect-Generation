import streamlit as st
import requests

API_URL = "http://127.0.0.1:5000"  # Flask backend URL

# ----------------- Session State -----------------
if "token" not in st.session_state:
    st.session_state["token"] = None

# ----------------- Register Function -----------------
def register_user(name, email, password):
    payload = {"name": name, "email": email, "password": password}
    response = requests.post(f"{API_URL}/register", json=payload)
    return response.json(), response.status_code

# ----------------- Login Function -----------------
def login_user(email, password):
    payload = {"email": email, "password": password}
    response = requests.post(f"{API_URL}/login", json=payload)
    return response.json(), response.status_code

# ----------------- Profile Function -----------------
def get_profile(token):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{API_URL}/profile", headers=headers)
    return response.json(), response.status_code

# ----------------- Streamlit UI -----------------
st.set_page_config(page_title="Toonify Login", page_icon="🎨", layout="centered")

st.title("🎨 Toonify - Login/Register")

menu = ["Login", "Register"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Register":
    st.subheader("Create a New Account")
    name = st.text_input("Full Name")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Register"):
        if name and email and password:
            result, status = register_user(name, email, password)
            if status == 201:
                st.success("✅ Registration successful! Please log in.")
            else:
                st.error(result.get("error", "Registration failed"))
        else:
            st.warning("⚠️ Please fill all fields")

elif choice == "Login":
    st.subheader("Login to Your Account")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if email and password:
            result, status = login_user(email, password)
            if status == 200:
                st.success("✅ Login successful!")
                st.session_state["token"] = result["token"]

                # Fetch profile
                profile, _ = get_profile(st.session_state["token"])
                st.write(profile)

                st.write("### 🎨 Now you can use Toonify filters below")
                uploaded_file = st.file_uploader("Upload an image", type=["jpg", "png", "jpeg"])

                if uploaded_file is not None:
                    st.image(uploaded_file, caption="Uploaded Image", use_column_width=True)
                    st.info("⚡ Cartoon effects module will be integrated here")
            else:
                st.error(result.get("error", "Login failed"))
        else:
            st.warning("⚠️ Please enter both email and password")
