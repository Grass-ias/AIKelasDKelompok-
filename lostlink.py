import streamlit as st
import google.generativeai as genai
from PIL import Image
import os
import datetime
import sqlite3
import time
import json
import re

st.set_page_config(
    page_title="LostLink AI - Campus Lost & Found Matcher",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap');

    html, body, textarea, input, select, p, label, li, span, [class*="css"] {
        font-family: 'Inter', sans-serif;
        font-size: 1.1rem !important;
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
    }

    .main-header {
        background: linear-gradient(135deg, #6366F1 0%, #3B82F6 50%, #10B981 100%);
        padding: 35px 30px;
        border-radius: 20px;
        margin-bottom: 35px;
        box-shadow: 0 10px 30px rgba(99, 102, 241, 0.2);
        color: white;
        text-align: left;
    }
    
    .main-header h1 {
        margin: 0;
        font-size: 3rem !important;
        font-weight: 800;
        letter-spacing: -1.5px;
        line-height: 1.1;
    }
    
    .main-header p {
        margin: 12px 0 0 0;
        font-size: 1.25rem !important;
        opacity: 0.95;
        font-weight: 300;
        letter-spacing: 0.5px;
    }

    .item-card {
        background-color: var(--secondary-background-color);
        border: 1px solid rgba(128, 128, 128, 0.15);
        border-radius: 16px;
        padding: 22px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.04);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        margin-bottom: 20px;
    }
    
    .item-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 24px rgba(0, 0, 0, 0.08);
        border-color: rgba(99, 102, 241, 0.4);
    }

    .item-card p, .item-card div, .match-card p, .match-card div {
        font-size: 1.15rem !important;
    }

    .badge-id {
        background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%);
        color: white !important;
        padding: 6px 14px;
        border-radius: 8px;
        font-size: 1rem !important;
        font-weight: 800 !important;
        letter-spacing: 0.5px;
        display: inline-block;
        box-shadow: 0 4px 10px rgba(99, 102, 241, 0.25);
        margin-bottom: 12px;
    }
    
    .badge-status {
        background: linear-gradient(135deg, #EF4444 0%, #DC2626 100%);
        color: white !important;
        padding: 6px 14px;
        border-radius: 8px;
        font-size: 1rem !important;
        font-weight: 800 !important;
        letter-spacing: 0.5px;
        display: inline-block;
        box-shadow: 0 4px 10px rgba(239, 68, 68, 0.25);
        margin-left: 10px;
        margin-bottom: 12px;
    }
    
    .badge-time {
        font-size: 0.95rem !important;
        color: #888888;
        font-weight: 500;
        margin-bottom: 10px;
    }

    div.stButton > button {
        background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%) !important;
        color: white !important;
        border: none !important;
        padding: 12px 28px !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        font-size: 1.15rem !important;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3) !important;
        transition: all 0.3s ease !important;
    }
    
    div.stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 20px rgba(99, 102, 241, 0.4) !important;
        background: linear-gradient(135deg, #4F46E5 0%, #3730A3 100%) !important;
    }

    .stForm {
        border: 1px solid rgba(128, 128, 128, 0.15) !important;
        border-radius: 16px !important;
        padding: 25px !important;
        background-color: var(--secondary-background-color) !important;
    }

    .match-card {
        background-color: var(--secondary-background-color);
        border-radius: 16px;
        padding: 22px;
        margin-bottom: 20px;
        transition: transform 0.2s ease;
    }
    .match-card:hover {
        transform: translateY(-2px);
    }
    
    .glowing-green {
        border: 2px solid #22c55e !important;
        box-shadow: 0 0 15px rgba(34, 197, 94, 0.4) !important;
    }
    .glowing-light-green {
        border: 2px solid #84cc16 !important;
        box-shadow: 0 0 12px rgba(132, 204, 22, 0.3) !important;
    }
    .glowing-yellow {
        border: 2px solid #eab308 !important;
        box-shadow: 0 0 10px rgba(234, 179, 8, 0.25) !important;
    }

    .badge-percent {
        color: white !important;
        padding: 6px 14px;
        border-radius: 8px;
        font-size: 1rem !important;
        font-weight: 800 !important;
        letter-spacing: 0.5px;
        display: inline-block;
        margin-left: 10px;
        margin-bottom: 12px;
    }
    .badge-percent-green {
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%) !important;
        box-shadow: 0 4px 10px rgba(34, 197, 94, 0.25) !important;
    }
    .badge-percent-light-green {
        background: linear-gradient(135deg, #84cc16 0%, #65a30d 100%) !important;
        box-shadow: 0 4px 10px rgba(132, 204, 22, 0.25) !important;
    }
    .badge-percent-yellow {
        background: linear-gradient(135deg, #eab308 0%, #ca8a04 100%) !important;
        box-shadow: 0 4px 10px rgba(234, 179, 8, 0.25) !important;
    }
</style>
""", unsafe_allow_html=True)

DB_PATH = "lostlink_basisdata.db"
IMAGE_DIR = "gambar_unggahan"

os.makedirs(IMAGE_DIR, exist_ok=True)

def init_database():
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()
    cursor.execute("PRAGMA table_info(lost_items)")
    columns = [info[1] for info in cursor.fetchall()]
    if columns and 'location' not in columns:
        cursor.execute("DROP TABLE lost_items")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lost_items (
            id TEXT PRIMARY KEY,
            description TEXT,
            location TEXT,
            status TEXT DEFAULT 'Hilang',
            image_path TEXT DEFAULT '',
            timestamp TEXT
        )
    """)
    connection.commit()
    connection.close()

init_database()

def get_db_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def generate_unique_id():
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT id FROM lost_items")
    rows = cursor.fetchall()
    connection.close()
    
    if not rows:
        return "LST-101"
    
    max_number = 100
    for row in rows:
        item_id = row['id']
        if item_id.startswith("LST-"):
            try:
                number = int(item_id.split("-")[1])
                if number > max_number:
                    max_number = number
            except ValueError:
                pass
    return f"LST-{max_number + 1}"

def save_lost_item(description, location):
    if not description.strip():
        st.error("⚠️ Deskripsi barang hilang wajib diisi!")
        return
    if not location.strip():
        st.error("⚠️ Lokasi terakhir barang hilang wajib diisi!")
        return
    try:
        unique_id = generate_unique_id()
        current_time = datetime.datetime.now().strftime("%d %b %Y, %H:%M WIB")
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO lost_items (id, description, location, status, image_path, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
            (unique_id, description, location, 'Hilang', '', current_time)
        )
        connection.commit()
        connection.close()
        st.success(f"✅ Laporan berhasil disimpan ke SQLite! ID: **{unique_id}**")
        st.balloons()
    except Exception as exception:
        st.error(f"❌ Terjadi kesalahan dalam penyimpanan laporan: {exception}")

def render_glowing_card(match):
    percentage = match["percentage"]
    if percentage >= 80:
        glow_class = "glowing-green"
        badge_class = "badge-percent-green"
        status_label = "Sangat Yakin"
    elif percentage >= 50:
        glow_class = "glowing-light-green"
        badge_class = "badge-percent-light-green"
        status_label = "Cukup Yakin"
    else:
        glow_class = "glowing-yellow"
        badge_class = "badge-percent-yellow"
        status_label = "Kurang Yakin"
        
    st.markdown(f"""
    <div class="match-card {glow_class}">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; flex-wrap: wrap; gap: 10px;">
            <div>
                <span class="badge-id">{match['id']}</span>
                <span class="badge-percent {badge_class}">{percentage}% Cocok ({status_label})</span>
            </div>
            <div class="badge-time">📅 Dilaporkan pada: {match['timestamp']}</div>
        </div>
        <p style="margin: 10px 0 5px 0; font-weight: 600; color: var(--text-color);">📍 Lokasi Terakhir:</p>
        <p style="color: var(--text-color); margin-bottom: 15px; background-color: rgba(128,128,128,0.04); padding: 8px 12px; border-radius: 6px;">{match['location']}</p>
        <p style="margin: 10px 0 5px 0; font-weight: 600; color: var(--text-color);">📝 Deskripsi Barang Hilang:</p>
        <div style="background-color: rgba(128,128,128,0.05); padding: 12px 16px; border-radius: 8px; border-left: 4px solid #6366F1; font-style: italic; margin-bottom: 15px;">
            "{match['description']}"
        </div>
        <p style="margin: 10px 0 5px 0; font-weight: 600; color: var(--text-color);">🤖 Analisis Kesesuaian AI:</p>
        <div style="background-color: rgba(99,102,241,0.06); padding: 12px 16px; border-radius: 8px; border: 1px dashed #6366F1; font-weight: 500;">
            {match['reason']}
        </div>
    </div>
    """, unsafe_allow_html=True)

def analyze_matches(found_description, found_image_file, api_configured):
    if not found_description.strip():
        st.error("⚠️ Deskripsi barang temuan wajib diisi!")
        return
    if not found_image_file:
        st.error("⚠️ Foto barang temuan wajib diunggah!")
        return
    if not api_configured:
        st.error("⚠️ Google Gemini API Key belum dikonfigurasi! Harap masukkan API Key Anda di panel kiri (sidebar) terlebih dahulu.")
        return
    
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM lost_items")
    database_count = cursor.fetchone()[0]
    connection.close()
    
    if database_count == 0:
        st.warning("⚠️ Database kosong. Silakan laporkan barang hilang terlebih dahulu di tab 'Lapor Barang Hilang' agar ada data pembanding.")
        return
        
    try:
        with st.spinner("🤖 AI sedang membandingkan gambar dan teks temuan dengan database barang hilang..."):
            found_pil_image = Image.open(found_image_file)
            
            connection = get_db_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT id, description, location FROM lost_items")
            database_items = cursor.fetchall()
            connection.close()
            
            lost_database_text = ""
            for item in database_items:
                lost_database_text += f"- ID: {item['id']}\n  Deskripsi Hilang: {item['description']}\n  Lokasi Terakhir: {item['location']}\n\n"
            
            prompt = f"""Kamu adalah sistem pencocok barang. Bandingkan gambar dan teks temuan ini dengan daftar barang hilang berikut. Analisis kemiripan visual (warna, bentuk) dan semantik teks. Berikan persentase kecocokan tertinggi dengan salah satu barang hilang, dan jelaskan alasan logisnya.

=== BARANG TEMUAN YANG DIUNGGAH ===
Deskripsi Temuan: {found_description}

=== DAFTAR BARANG HILANG ===
{lost_database_text}

=== INSTRUKSI KELUARAN WAJIB ===
Kamu HARUS mengembalikan hasil analisis HANYA berupa objek JSON yang valid. Jangan sertakan teks penjelasan lain di luar JSON. Jangan sertakan kata pengantar atau penutup.

Skema JSON yang wajib digunakan:
{{
  "matches": [
    {{
      "id": "ID_BARANG_HILANG",
      "percentage": PERSENTASE_KECOCOKAN_SEBAGAI_INTEGER,
      "reason": "Alasan singkat mengapa barang ini cocok dalam maksimal 2 kalimat"
    }}
  ]
}}

Berikan maksimal 3 barang hilang dengan kecocokan tertinggi. Urutkan berdasarkan persentase kecocokan dari yang terbesar ke terkecil.
"""
            model = genai.GenerativeModel('gemini-2.5-flash')
            response = model.generate_content([prompt, found_pil_image])
            result_text = response.text
            
            cleaned_json = result_text.strip()
            if cleaned_json.startswith("```"):
                cleaned_json = re.sub(r'^```(?:json)?\n', '', cleaned_json, flags=re.IGNORECASE)
                cleaned_json = re.sub(r'\n```$', '', cleaned_json)
            cleaned_json = cleaned_json.strip()
            
            try:
                data = json.loads(cleaned_json)
            except Exception as exception:
                try:
                    start_index = cleaned_json.find('{')
                    end_index = cleaned_json.rfind('}')
                    if start_index != -1 and end_index != -1:
                        json_string = cleaned_json[start_index:end_index+1]
                        data = json.loads(json_string)
                    else:
                        raise exception
                except Exception as secondary_exception:
                    raise ValueError(f"Gagal mem-parsing format JSON AI: {secondary_exception}. Output asli AI: {result_text}")
            
            matches_list = data.get("matches", [])
            valid_matches = []
            
            connection = get_db_connection()
            cursor = connection.cursor()
            for match in matches_list:
                item_id = match.get("id")
                percentage = match.get("percentage", 0)
                reason = match.get("reason", "")
                
                cursor.execute("SELECT description, location, status, timestamp FROM lost_items WHERE id = ?", (item_id,))
                row = cursor.fetchone()
                if row:
                    valid_matches.append({
                        "id": item_id,
                        "percentage": percentage,
                        "reason": reason,
                        "description": row["description"],
                        "location": row["location"],
                        "status": row["status"],
                        "timestamp": row["timestamp"]
                    })
            connection.close()
            
            st.markdown("### ✨ Hasil Pencocokan AI:")
            if not valid_matches:
                st.info("⚠️ Tidak ditemukan barang hilang yang cocok di database berdasarkan analisis AI.")
            else:
                st.success(f"Ditemukan {len(valid_matches)} kemungkinan kecocokan barang hilang!")
                for match in valid_matches:
                    render_glowing_card(match)
                    
    except Exception as exception:
        st.error(f"❌ Terjadi kesalahan saat memproses pencocokan AI: {exception}")
        st.info("💡 Pastikan API Key Anda valid dan model Gemini dikonfigurasi dengan benar.")

def render_admin_dashboard():
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT id, description, location, status, timestamp FROM lost_items")
    database_items = cursor.fetchall()
    connection.close()

    if not database_items:
        st.info("📂 Saat ini tidak ada laporan barang hilang terdaftar dalam database.")
        return
        
    column_title, column_reset = st.columns([5, 1])
    with column_reset:
        if st.button("🗑️ Reset Database", help="Hapus semua laporan barang hilang di SQLite"):
            try:
                connection = get_db_connection()
                cursor = connection.cursor()
                cursor.execute("DELETE FROM lost_items")
                connection.commit()
                connection.close()
                
                for file_name in os.listdir(IMAGE_DIR):
                    file_path = os.path.join(IMAGE_DIR, file_name)
                    if os.path.isfile(file_path):
                        try:
                            os.remove(file_path)
                        except Exception:
                            pass
                
                st.success("Database berhasil di-reset!")
                time.sleep(1)
                st.rerun()
            except Exception as exception:
                st.error(f"Gagal melakukan reset database: {exception}")

    st.markdown("---")
    
    for item in database_items:
        st.markdown(f"""
        <div class="item-card">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; flex-wrap: wrap; gap: 10px;">
                <div>
                    <span class="badge-id">{item['id']}</span>
                    <span class="badge-status">Status: {item['status']}</span>
                </div>
                <div class="badge-time">📅 Dilaporkan pada: {item['timestamp']}</div>
            </div>
            <p style="margin: 10px 0 5px 0; font-weight: 600; color: var(--text-color);">📍 Lokasi Terakhir:</p>
            <p style="color: var(--text-color); margin-bottom: 15px; background-color: rgba(128,128,128,0.04); padding: 8px 12px; border-radius: 6px;">{item['location']}</p>
            <p style="margin: 10px 0 5px 0; font-weight: 600; color: var(--text-color);">📝 Deskripsi Barang:</p>
            <div style="background-color: rgba(128,128,128,0.08); padding: 12px 16px; border-radius: 8px; border-left: 4px solid #6366F1; font-style: italic;">
                "{item['description']}"
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button(f"Hapus {item['id']}", key=f"del_{item['id']}"):
            try:
                connection = get_db_connection()
                cursor = connection.cursor()
                cursor.execute("DELETE FROM lost_items WHERE id = ?", (item['id'],))
                connection.commit()
                connection.close()
                
                st.success(f"Laporan {item['id']} berhasil dihapus!")
                time.sleep(1)
                st.rerun()
            except Exception as exception:
                st.error(f"Gagal menghapus item dari database: {exception}")
            
        st.markdown("<br>", unsafe_allow_html=True)

st.sidebar.title("Configuration")

env_api_key = os.environ.get("GEMINI_API_KEY", "")
api_key = env_api_key
api_configured = False

with st.sidebar.expander("⚙️ Konfigurasi API Key", expanded=False):
    input_api_key = st.text_input(
        "Masukkan Gemini API Key:",
        type="password",
        value=env_api_key,
        placeholder="AIzaSy...",
        help="Dapatkan API key dari Google AI Studio."
    )

    if input_api_key:
        api_key = input_api_key

    if api_key:
        try:
            genai.configure(api_key=api_key)
            api_configured = True
            st.success("✅ Gemini API Terkonfigurasi")
        except Exception as e:
            st.error(f"❌ Konfigurasi gagal: {e}")
    else:
        st.warning("⚠️ API Key belum di-set. Silakan isi di atas.")

st.sidebar.markdown("---")
st.sidebar.markdown("""
### 💡 Cara Demo Aplikasi:
1. Masukkan **Gemini API Key** Anda di panel konfigurasi di atas.
2. Buka tab **Lapor Barang Hilang**, isi deskripsi barang dan lokasi terakhir, lalu kirim.
3. Buka tab **Lapor Barang Ditemukan**, isi deskripsi temuan, unggah foto barang yang ditemukan, lalu klik **Cocokkan dengan AI**.
4. Lihat analisis pencocokan visual & semantik yang dihasilkan Gemini!
5. Kelola atau hapus laporan di tab **Database Admin**.
6. Aplikasi ini dijalankan melalui file **lostlink.py**.
""")

st.markdown("""
<div class="main-header">
    <h1>LostLink AI 🔍</h1>
    <p>Platform Campus Lost & Found Cerdas Berbasis Integrasi AI Multimodal (Gemini 1.5 Flash)</p>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs([
    "📥 Lapor Barang Hilang", 
    "⚡ Lapor Barang Ditemukan (AI Matcher)", 
    "📂 Database Admin"
])

with tab1:
    st.markdown("### 📥 Laporkan Barang Hilang")
    st.write("Silakan isi deskripsi detail barang yang hilang beserta lokasi terakhir untuk dimasukkan ke database pencarian.")

    with st.form("form_lost_item", clear_on_submit=True):
        lost_description = st.text_area(
            "Deskripsi Barang Hilang", 
            placeholder="Contoh: Kunci mobil Honda berwarna hitam dengan gantungan kunci karet bentuk astronot biru.",
            height=150
        )
        
        location = st.text_input(
            "Lokasi Terakhir",
            placeholder="Contoh: Sekitar area kantin teknik dekat lift gedung F"
        )
            
        submit_lost = st.form_submit_button("Lapor Barang Hilang")

        if submit_lost:
            save_lost_item(lost_description, location)

with tab2:
    st.markdown("### ⚡ Pencocokan Barang Temuan (Gemini AI)")
    st.write("Unggah foto barang yang Anda temukan untuk dianalisis oleh AI dan dicocokkan dengan database laporan barang hilang.")

    col_input, col_preview = st.columns([3, 2])
    
    with col_input:
        found_description = st.text_area(
            "Deskripsi Barang Temuan", 
            placeholder="Contoh: Ditemukan gantungan kunci astronot berwarna biru dengan kunci mobil hitam di dekat meja kantin.",
            height=140
        )
        
        found_image_file = st.file_uploader(
            "Unggah Foto Barang Temuan (jpg, jpeg, png)", 
            type=["jpg", "jpeg", "png"],
            key="found_image_uploader"
        )
        
        match_button = st.button("🧩 Cocokkan dengan AI")

    with col_preview:
        if found_image_file:
            try:
                st.markdown("**Pratinjau Gambar Temuan:**")
                st.image(found_image_file, width=280, caption="Gambar Barang Temuan")
            except Exception as e:
                st.error(f"Gagal menampilkan pratinjau gambar: {e}")

    if match_button:
        analyze_matches(found_description, found_image_file, api_configured)

with tab3:
    render_admin_dashboard()
