import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="EdTech Platform", layout="centered")

USER_FILE = "users.csv"
DATA_FILE = "data.csv"

# ================= FILE INIT =================
if not os.path.exists(USER_FILE):
    pd.DataFrame(columns=["username", "password", "role"]).to_csv(USER_FILE, index=False)

if not os.path.exists(DATA_FILE):
    pd.DataFrame(columns=["username","name","phone","university","skills","experience"]).to_csv(DATA_FILE, index=False)

def load_users():
    return pd.read_csv(USER_FILE)

def save_users(df):
    df.to_csv(USER_FILE, index=False)

def load_data():
    return pd.read_csv(DATA_FILE)

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

# ================= AUTO ADMIN FIX =================
users = load_users()

# adminni har safar tozalab qayta qo‘shadi (bug bo‘lmaydi)
users = users[users["username"] != "admin"]

new_admin = pd.DataFrame([["admin", "123", "admin"]],
                         columns=["username", "password", "role"])

users = pd.concat([users, new_admin], ignore_index=True)
save_users(users)

# ================= SESSION =================
if "user" not in st.session_state:
    st.session_state.user = None
    st.session_state.role = None

# ================= TITLE =================
st.title("🎓 EdTech Karyera Platformasi")

# ================= AUTH =================
menu = st.sidebar.selectbox("Menu", ["Login", "Register"])

if st.session_state.user:
    menu = "Dashboard"

# ================= LOGIN =================
if menu == "Login":
    st.subheader("Tizimga kirish")

    username = st.text_input("Foydalanuvchi nomi")

    users = load_users()
    user_row = users[users["username"] == username]

    if not user_row.empty:
        role = user_row.iloc[0]["role"]

        # ADMIN LOGIN
        if role == "admin":
            password = st.text_input("Parol", type="password")

            if st.button("Kirish"):
                real_pass = str(user_row.iloc[0]["password"]).strip()

                if password.strip() == real_pass:
                    st.session_state.user = username
                    st.session_state.role = role
                    st.success("✅ Admin login")
                    st.rerun()
                else:
                    st.error("❌ Parol xato")

        # USER LOGIN (PAROLSIZ)
        else:
            if st.button("Kirish"):
                st.session_state.user = username
                st.session_state.role = role
                st.success("✅ Muvaffaqiyatli kirildi")
                st.rerun()

    else:
        st.warning("⚠️ Bunday user yo‘q, ro‘yxatdan o‘ting")

# ================= REGISTER =================
elif menu == "Register":
    st.subheader("Ro‘yxatdan o‘tish")

    username = st.text_input("Foydalanuvchi nomi")

    if st.button("Ro‘yxatdan o‘tish"):
        users = load_users()

        if username in users["username"].values:
            st.error("❌ Username band")
        else:
            role = "user"
            password = ""

            new_user = pd.DataFrame([[username, password, role]],
                                    columns=users.columns)

            users = pd.concat([users, new_user], ignore_index=True)
            save_users(users)

            st.success("✅ Ro‘yxatdan o‘tildi")

# ================= DASHBOARD =================
elif menu == "Dashboard":
    st.sidebar.success(f"👤 {st.session_state.user}")

    page = st.sidebar.selectbox(
        "Bo‘lim",
        ["📄 Resume", "🤖 AI Resume", "📊 Admin Panel", "🚪 Logout"]
    )

    # LOGOUT
    if page == "🚪 Logout":
        st.session_state.user = None
        st.session_state.role = None
        st.rerun()

    # ================= RESUME =================
    elif page == "📄 Resume":
        st.header("Resume yaratish")

        name = st.text_input("Ism")
        phone = st.text_input("Telefon")
        university = st.text_input("Universitet")

        skills = st.text_area("Ko‘nikmalar")
        experience = st.text_area("Tajriba")

        if st.button("Saqlash"):
            df = load_data()

            new = pd.DataFrame([[
                st.session_state.user,
                name, phone, university,
                skills, experience
            ]], columns=df.columns)

            df = pd.concat([df, new], ignore_index=True)
            save_data(df)

            st.success("✅ Resume saqlandi")

    # ================= AI RESUME =================
    elif page == "🤖 AI Resume":
        st.header("AI Resume Generator")

        role = st.text_input("Kasbingiz (masalan: Python Developer)")
        skills = st.text_area("Skilllaringiz")

        if st.button("Generate"):
            text = f"""
Men {role} sifatida ishlashga qiziqaman.
Mening asosiy ko‘nikmalarim: {skills}.
Men tez o‘rganaman, jamoada ishlashni yaxshi bilaman va mas'uliyatliman.
            """
            st.success("✅ Tayyor!")
            st.write(text)

    # ================= ADMIN =================
    elif page == "📊 Admin Panel":
        if st.session_state.role != "admin":
            st.error("❌ Siz admin emassiz")
        else:
            st.header("Admin Panel")

            df = load_data()

            st.subheader("📋 Barcha ma'lumotlar")
            st.dataframe(df)

            st.subheader("📊 Statistika")
            st.write("👥 Userlar soni:", len(df))

            if not df.empty:
                st.write("🎓 Universitetlar kesimida:")
                st.bar_chart(df["university"].value_counts())  