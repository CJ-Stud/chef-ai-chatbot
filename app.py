import streamlit as st
from google import genai
from google.genai import types

# 1. Konfigurasi Halaman Streamlit
st.set_page_config(page_title="Chef AI - Asisten Memasakmu", page_icon="🍳")
st.title("🍳 Chef AI: Ahli Resep & Memasak")
st.write("Tanyakan resep apa saja, mulai dari nasi goreng, mie goreng, hingga tips dapur!")

# 2. Input API Key dari User
with st.sidebar:
    st.header("Pengaturan")
    gemini_key = st.text_input("Masukkan Gemini API Key:", type="password")
    st.markdown("[Dapatkan Gemini API Key di sini](https://aistudio.google.com/)")
    
    if st.button("Hapus Riwayat Obrolan"):
        st.session_state.messages = []
        st.rerun()

# 3. Inisialisasi Riwayat Obrolan
if "messages" not in st.session_state:
    st.session_state.messages = []

# 4. Menampilkan Riwayat Obrolan
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 5. Logika Utama Chatbot
if prompt := st.chat_input("Mau masak apa hari ini?"):
    if not gemini_key:
        st.error("Silakan masukkan Gemini API Key Anda di sidebar terlebih dahulu!")
        st.stop()
        
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    try:
        client = genai.Client(api_key=gemini_key)
        
        formatted_history = []
        for msg in st.session_state.messages[:-1]:
            formatted_history.append(
                types.Content(
                    role="user" if msg["role"] == "user" else "model",
                    parts=[types.Part.from_text(text=msg["content"])]
                )
            )

        system_instruction = (
            "Anda adalah seorang Chef profesional dan Ahli Memasak yang ramah, berpengalaman, dan detail. "
            "Tugas Anda adalah memberikan resep makanan, tips memasak, "
            "atau solusi jika user kekurangan bahan makanan. "
            "Selalu berikan langkah-langkah yang jelas, takaran bahan yang mudah dipahami."
        )

        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            
            chat = client.chats.create(
                model="gemini-2.5-flash",
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.7,
                ),
                history=formatted_history
            )
            
            # PERBAIKAN DI SINI: Menggunakan `.send_message_stream()` tanpa parameter `stream=True`
            response_stream = chat.send_message_stream(prompt)
            for chunk in response_stream:
                full_response += chunk.text
                message_placeholder.markdown(full_response + "▌")
                
            message_placeholder.markdown(full_response)
            
        st.session_state.messages.append({"role": "assistant", "content": full_response})

    except Exception as e:
        st.error(f"Terjadi kesalahan: {e}")
