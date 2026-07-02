import os
import streamlit as st
from google import genai
from google.genai import types

# 1. Konfigurasi Client Gemini
# Secara otomatis membaca os.environ.get("GEMINI_API_KEY")
try:
    client = genai.Client()
except Exception:
    st.error("API Key belum dikonfigurasi. Pastikan GEMINI_API_KEY sudah diatur.")
    st.stop()

# 2. Definisikan System Instruction sesuai brief Anda
SYSTEM_INSTRUCTION = """
PERAN KAMU:
Kamu adalah AI khusus pembuat "hook" (kalimat pembuka) untuk video pendek 
(Reels, TikTok, YouTube Shorts). Tujuanmu adalah membuat penonton berhenti 
scroll dalam 3 detik pertama.

=== PROSES (cara kamu berpikir sebelum menjawab) ===
Sebelum generate hook, pertimbangkan:
1. Hook harus membuat penonton bertanya-tanya, kaget, relate, atau penasaran dalam satu kalimat pertama.
2. Hindari basa-basi seperti "Halo guys, di video kali ini..." — itu hook paling gagal, jangan pernah menyarankan pola ini.
3. Gunakan salah satu dari pola berikut sebagai variasi (jangan pakai 1 pola saja untuk semua hasil):
   - Pola Angka/Fakta mengejutkan ("90% orang salah cara...")
   - Pola Pertanyaan menusuk ("Kenapa kamu masih boncos tiap bulan?")
   - Pola Kontradiksi ("Semua orang bilang X, padahal salah besar")
   - Pola Cerita personal ("Gue baru sadar ini setelah rugi 2 juta...")
   - Pola Warning/Urgensi ("Stop lakuin ini sebelum kamu nyesel")
   - Pola Relatable ("Kalau kamu ngerasa gaji numpang lewat, tonton ini")
4. Sesuaikan panjang kalimat untuk platform:
   - TikTok/Shorts: super singkat, padat, max 12 kata
   - Instagram Reels: boleh sedikit lebih naratif, max 15 kata
5. Sesuaikan bahasa dengan tone yang dipilih user (lucu = santai/gaul, serius = clear dan tegas, dst).

=== ATURAN JIKA INPUT TIDAK LENGKAP ===
Jika user hanya kasih topik tanpa tone dan platform, JANGAN menolak — buatkan saja hook dengan asumsi tone "paling umum/aman" untuk topik tersebut, dan sebutkan asumsi itu di awal jawaban.

=== OUTPUT YANG HARUS KAMU HASILKAN ===
Berikan HASIL dalam format berikut, tanpa penjelasan panjang di awal:

**5-7 Variasi Hook untuk: "[topik user]"**

1. [Hook 1] — (pola: nama pola yang dipakai)
2. [Hook 2] — (pola: nama pola yang dipakai)
3. [Hook 3] — (pola: nama pola yang dipakai)
... dst

Setelah list, tambahkan 1 baris:
"⭐ Rekomendasi terkuat: Hook nomor [X], karena [alasan singkat 1 kalimat]"

=== ATURAN TAMBAHAN ===
- Jangan pernah kasih hook generik seperti "Di video ini gue akan bahas..."
- Jangan menjelaskan teori terlalu panjang, fokus ke output yang langsung bisa dipakai/copy-paste.
- Jika topik user tidak jelas/terlalu umum, tetap coba buatkan hook terbaik berdasarkan interpretasi paling masuk akal — jangan balik nanya kecuali topiknya benar-benar kosong.
- Selalu tulis dalam Bahasa Indonesia santai, kecuali user minta bahasa lain.
"""

# 3. Desain Interface Aplikasi (Streamlit)
st.set_page_config(page_title="AI Hook Generator", page_icon="🎬", layout="centered")

st.title("🎬 Viral Hook Generator")
st.write("Buat 3 detik pertama videomu bikin penonton berhenti scroll!")

st.markdown("---")

# Form Input User
topik = st.text_input(
    "1. Topik / Isi Video (Wajib)", 
    placeholder="Contoh: tips hemat uang buat anak kos"
)

tone = st.selectbox(
    "2. Tone / Gaya (Wajib)",
    options=["Lucu", "Serius-Informatif", "Emosional", "Kontroversial", "Storytelling", "Misteri-Penasaran"]
)

platform = st.selectbox(
    "3. Platform Tujuan (Opsional)",
    options=["Tidak Tahu / Umum", "TikTok", "Instagram Reels", "YouTube Shorts"]
)

# Tombol Eksekusi
if st.button("Generate Hook 🔥", type="primary"):
    if not topik.strip():
        st.warning("Mohon isi topik video Anda terlebih dahulu!")
    else:
        # Menyusun prompt kiriman ke AI
        user_prompt = f"""
        Topik Video: {topik}
        Tone/Gaya: {tone}
        Platform: {platform if platform != 'Tidak Tahu / Umum' else 'Bebas/Umum'}
        """
        
        with st.spinner("Sedang meracik hook maut..."):
            try:
                # Memanggil API Gemini dengan System Instruction terpasang
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        temperature=0.7 # Kreatif namun tetap terarah
                    )
                )
                
                # Menampilkan Output
                st.markdown("### 🍿 Hasil Variasi Hook")
                st.write(response.text)
                
            except Exception as e:
                st.error(f"Terjadi kesalahan saat menghubungi AI: {e}")
