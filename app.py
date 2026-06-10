import streamlit as st
import google.generativeai as genai
from PIL import Image
import os
import datetime
import sqlite3
import time
import json
import re

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="LostLink AI - Campus Lost & Found Matcher",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS FOR PREMIUM AESTHETICS ---
st.markdown("""
<style>
    /* Google Fonts Import */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap');

    /* Global Typography Reset */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
    }

    /* Main Modern Header Banner */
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
        font-size: 3rem;
        font-weight: 800;
        letter-spacing: -1.5px;
        line-height: 1.1;
    }
    
    .main-header p {
        margin: 12px 0 0 0;
        font-size: 1.2rem;
        opacity: 0.95;
        font-weight: 300;
        letter-spacing: 0.5px;
    }

    /* Custom Cards for Database items */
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

    /* Styled Badges */
    .badge-id {
        background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%);
        color: white !important;
        padding: 6px 14px;
        border-radius: 8px;
        font-size: 0.85rem;
        font-weight: 700;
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
        font-size: 0.85rem;
        font-weight: 700;
        letter-spacing: 0.5px;
        display: inline-block;
        box-shadow: 0 4px 10px rgba(239, 68, 68, 0.25);
        margin-left: 10px;
        margin-bottom: 12px;
    }
    
    .badge-time {
        font-size: 0.85rem;
        color: #888888;
        font-weight: 500;
        margin-bottom: 10px;
    }

    /* Primary Accent Buttons overrides */
    div.stButton > button {
        background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%) !important;
        color: white !important;
        border: none !important;
        padding: 10px 24px !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3) !important;
        transition: all 0.3s ease !important;
    }
    
    div.stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 20px rgba(99, 102, 241, 0.4) !important;
        background: linear-gradient(135deg, #4F46E5 0%, #3730A3 100%) !important;
    }

    /* Form and container enhancements */
    .stForm {
        border: 1px solid rgba(128, 128, 128, 0.15) !important;
        border-radius: 16px !important;
        padding: 25px !important;
        background-color: var(--secondary-background-color) !important;
    }

    /* --- Glowing Cards CSS for Tab 2 Match Results --- */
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

    /* Badge Percentages */
    .badge-percent {
        color: white !important;
        padding: 6px 14px;
        border-radius: 8px;
        font-size: 0.85rem;
        font-weight: 700;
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

# --- DATABASE AND FOLDER CONFIGURATION ---
DB_PATH = "lostlink.db"
IMAGE_DIR = "uploaded_images"

# Automatically create image storage folder
os.makedirs(IMAGE_DIR, exist_ok=True)

# Initialize SQLite Database & Table (with Schema Upgrade Handling)
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Check current table columns for schema migration
    cursor.execute("PRAGMA table_info(lost_items)")
    columns = [info[1] for info in cursor.fetchall()]
    
    # If table exists but lacks new required columns (e.g. location), recreate it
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
    conn.commit()
    conn.close()

init_db()

# Helper to get connection with dictionary-like row access
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# Helper to generate a sequential unique ID
def generate_unique_id():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM lost_items")
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        return "LST-101"
    
    max_num = 100
    for row in rows:
        item_id = row['id']
        if item_id.startswith("LST-"):
            try:
                num = int(item_id.split("-")[1])
                if num > max_num:
                    max_num = num
            except ValueError:
                pass
    return f"LST-{max_num + 1}"

# --- SIDEBAR - API KEY CONFIGURATION ---
st.sidebar.title("Configuration")

# Try to get API key from environment variable first
env_api_key = os.environ.get("GEMINI_API_KEY", "")
api_key = env_api_key
api_configured = False

# Wrap configuration inside an expander for clean UI/UX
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

    # Verify and configure the API inside expander context
    if api_key:
        try:
            genai.configure(api_key=api_key)
            api_configured = True
            st.success("✅ Gemini API Terkonfigurasi")
        except Exception as e:
            st.error(f"❌ Konfigurasi gagal: {e}")
    else:
        st.warning("⚠️ API Key belum di-set. Silakan isi di atas.")

# Quick Guide in Sidebar (below expander)
st.sidebar.markdown("---")
st.sidebar.markdown("""
### 💡 Cara Demo Aplikasi:
1. Masukkan **Gemini API Key** Anda di panel konfigurasi di atas.
2. Buka tab **Lapor Barang Hilang**, isi deskripsi barang dan lokasi terakhir, lalu kirim.
3. Buka tab **Lapor Barang Ditemukan**, isi deskripsi temuan, unggah foto barang yang ditemukan, lalu klik **Cocokkan dengan AI**.
4. Lihat analisis pencocokan visual & semantik yang dihasilkan Gemini!
5. Kelola atau hapus laporan di tab **Database Admin**.
""")

# --- MAIN HERO BANNER ---
st.markdown("""
<div class="main-header">
    <h1>LostLink AI 🔍</h1>
    <p>Platform Campus Lost & Found Cerdas Berbasis Integrasi AI Multimodal (Gemini 1.5 Flash)</p>
</div>
""", unsafe_allow_html=True)

# --- TABS CREATION ---
tab1, tab2, tab3 = st.tabs([
    "📥 Lapor Barang Hilang", 
    "⚡ Lapor Barang Ditemukan (AI Matcher)", 
    "📂 Database Admin"
])

# ==========================================
# TAB 1: LAPOR BARANG HILANG (Pure Text Reporting)
# ==========================================
with tab1:
    st.markdown("### 📥 Laporkan Barang Hilang")
    st.write("Silakan isi deskripsi detail barang yang hilang beserta lokasi terakhir untuk dimasukkan ke database pencarian.")

    with st.form("form_lost_item", clear_on_submit=True):
        lost_desc = st.text_area(
            "Deskripsi Barang Hilang", 
            placeholder="Contoh: Kunci mobil Honda berwarna hitam dengan gantungan kunci karet bentuk astronot biru.",
            height=150
        )
        
        lost_location = st.text_input(
            "Lokasi Terakhir",
            placeholder="Contoh: Sekitar area kantin teknik dekat lift gedung F"
        )
            
        submit_lost = st.form_submit_button("Lapor Barang Hilang")

        if submit_lost:
            if not lost_desc.strip():
                st.error("⚠️ Deskripsi barang hilang wajib diisi!")
            elif not lost_location.strip():
                st.error("⚠️ Lokasi terakhir barang hilang wajib diisi!")
            else:
                try:
                    # Generate a unique custom ID
                    unique_id = generate_unique_id()
                    
                    # Record entry in SQLite database (image_path is empty)
                    current_time = datetime.datetime.now().strftime("%d %b %Y, %H:%M WIB")
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute(
                        "INSERT INTO lost_items (id, description, location, status, image_path, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
                        (unique_id, lost_desc, lost_location, 'Hilang', '', current_time)
                    )
                    conn.commit()
                    conn.close()
                    
                    st.success(f"✅ Laporan berhasil disimpan ke SQLite! ID: **{unique_id}**")
                    st.balloons()
                except Exception as e:
                    st.error(f"❌ Terjadi kesalahan dalam penyimpanan laporan: {e}")

# ==========================================
# TAB 2: LAPOR BARANG DITEMUKAN (AI MATCHING)
# ==========================================
with tab2:
    st.markdown("### ⚡ Pencocokan Barang Temuan (Gemini AI)")
    st.write("Unggah foto barang yang Anda temukan untuk dianalisis oleh AI dan dicocokkan dengan database laporan barang hilang.")

    col_input, col_preview = st.columns([3, 2])
    
    with col_input:
        found_desc = st.text_area(
            "Deskripsi Barang Temuan", 
            placeholder="Contoh: Ditemukan gantungan kunci astronot berwarna biru dengan kunci mobil hitam di dekat meja kantin.",
            height=140
        )
        
        found_image_file = st.file_uploader(
            "Unggah Foto Barang Temuan (jpg, jpeg, png)", 
            type=["jpg", "jpeg", "png"],
            key="found_image_uploader"
        )
        
        btn_match = st.button("🧩 Cocokkan dengan AI")

    with col_preview:
        if found_image_file:
            try:
                st.markdown("**Pratinjau Gambar Temuan:**")
                st.image(found_image_file, width=280, caption="Gambar Barang Temuan")
            except Exception as e:
                st.error(f"Gagal menampilkan pratinjau gambar: {e}")

    # Check database count for UI warnings
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM lost_items")
    db_count = cursor.fetchone()[0]
    conn.close()

    # Matching Logic Trigger
    if btn_match:
        if not found_desc.strip():
            st.error("⚠️ Deskripsi barang temuan wajib diisi!")
        elif not found_image_file:
            st.error("⚠️ Foto barang temuan wajib diunggah!")
        elif not api_configured:
            st.error("⚠️ Google Gemini API Key belum dikonfigurasi! Harap masukkan API Key Anda di panel kiri (sidebar) terlebih dahulu.")
        elif db_count == 0:
            st.warning("⚠️ Database kosong. Silakan laporkan barang hilang terlebih dahulu di tab 'Lapor Barang Hilang' agar ada data pembanding.")
        else:
            try:
                with st.spinner("🤖 AI sedang membandingkan gambar dan teks temuan dengan database barang hilang..."):
                    # Load found image using PIL
                    found_pil_img = Image.open(found_image_file)
                    
                    # Fetch comparison data from SQLite
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT id, description, location FROM lost_items")
                    db_items = cursor.fetchall()
                    conn.close()
                    
                    # Prepare list of lost items formatted in text
                    lost_database_text = ""
                    for item in db_items:
                        lost_database_text += f"- ID: {item['id']}\n  Deskripsi Hilang: {item['description']}\n  Lokasi Terakhir: {item['location']}\n\n"
                    
                    # Construct Prompt asking for strict JSON return schema
                    prompt = f"""Kamu adalah sistem pencocok barang. Bandingkan gambar dan teks temuan ini dengan daftar barang hilang berikut. Analisis kemiripan visual (warna, bentuk) dan semantik teks. Berikan persentase kecocokan tertinggi dengan salah satu barang hilang, dan jelaskan alasan logisnya.

=== BARANG TEMUAN YANG DIUNGGAH ===
Deskripsi Temuan: {found_desc}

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
                    
                    # Setup model
                    model = genai.GenerativeModel('gemini-2.5-flash')
                    
                    # Run multimodal inference
                    # Send prompt and found image (PIL format)
                    response = model.generate_content([prompt, found_pil_img])
                    result_text = response.text
                    
                    # Clean markdown code blocks from model response
                    cleaned_json = result_text.strip()
                    if cleaned_json.startswith("```"):
                        cleaned_json = re.sub(r'^```(?:json)?\n', '', cleaned_json, flags=re.IGNORECASE)
                        cleaned_json = re.sub(r'\n```$', '', cleaned_json)
                    cleaned_json = cleaned_json.strip()
                    
                    # Attempt parsing JSON
                    try:
                        data = json.loads(cleaned_json)
                    except Exception as e:
                        # Fallback parsing inside {...} string blocks
                        try:
                            start_idx = cleaned_json.find('{')
                            end_idx = cleaned_json.rfind('}')
                            if start_idx != -1 and end_idx != -1:
                                json_str = cleaned_json[start_idx:end_idx+1]
                                data = json.loads(json_str)
                            else:
                                raise e
                        except Exception as e2:
                            raise ValueError(f"Gagal mem-parsing format JSON AI: {e2}. Output asli AI: {result_text}")
                    
                    matches_list = data.get("matches", [])
                    valid_matches = []
                    
                    # Fetch metadata for parsed IDs from SQLite
                    conn = get_db_connection()
                    cursor = conn.cursor()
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
                    conn.close()
                    
                    # Render AI Matching Results (Glowing Cards)
                    st.markdown("### ✨ Hasil Pencocokan AI:")
                    if not valid_matches:
                        st.info("⚠️ Tidak ditemukan barang hilang yang cocok di database berdasarkan analisis AI.")
                    else:
                        st.success(f"Ditemukan {len(valid_matches)} kemungkinan kecocokan barang hilang!")
                        for m in valid_matches:
                            pct = m["percentage"]
                            
                            # Determine glow CSS borders and shadow classes based on thresholds
                            if pct >= 80:
                                glow_class = "glowing-green"
                                badge_class = "badge-percent-green"
                                status_label = "Sangat Yakin"
                            elif pct >= 50:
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
                                        <span class="badge-id">{m['id']}</span>
                                        <span class="badge-percent {badge_class}">{pct}% Cocok ({status_label})</span>
                                    </div>
                                    <div class="badge-time">📅 Dilaporkan pada: {m['timestamp']}</div>
                                </div>
                                <p style="margin: 10px 0 5px 0; font-weight: 600; color: var(--text-color);">📍 Lokasi Terakhir:</p>
                                <p style="color: var(--text-color); margin-bottom: 15px; background-color: rgba(128,128,128,0.04); padding: 8px 12px; border-radius: 6px;">{m['location']}</p>
                                <p style="margin: 10px 0 5px 0; font-weight: 600; color: var(--text-color);">📝 Deskripsi Barang Hilang:</p>
                                <div style="background-color: rgba(128,128,128,0.05); padding: 12px 16px; border-radius: 8px; border-left: 4px solid #6366F1; font-style: italic; margin-bottom: 15px;">
                                    "{m['description']}"
                                </div>
                                <p style="margin: 10px 0 5px 0; font-weight: 600; color: var(--text-color);">🤖 Analisis Kesesuaian AI:</p>
                                <div style="background-color: rgba(99,102,241,0.06); padding: 12px 16px; border-radius: 8px; border: 1px dashed #6366F1; font-weight: 500;">
                                    {m['reason']}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                            
            except Exception as e:
                st.error(f"❌ Terjadi kesalahan saat memproses pencocokan AI: {e}")
                st.info("💡 Pastikan API Key Anda valid dan model Gemini dikonfigurasi dengan benar.")

# ==========================================
# TAB 3: DATABASE ADMIN (Text Only)
# ==========================================
with tab3:
    st.markdown("### 📂 Database Laporan Barang Hilang")
    st.write("Kelola dan tinjau seluruh laporan barang hilang aktif yang tersimpan secara persisten.")

    # Fetch all data from SQLite
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, description, location, status, timestamp FROM lost_items")
    db_items = cursor.fetchall()
    conn.close()

    if not db_items:
        st.info("📂 Saat ini tidak ada laporan barang hilang terdaftar dalam database.")
    else:
        # Add a reset database button
        col_title, col_reset = st.columns([5, 1])
        with col_reset:
            if st.button("🗑️ Reset Database", help="Hapus semua laporan barang hilang di SQLite"):
                try:
                    # Execute DELETE query in SQLite
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM lost_items")
                    conn.commit()
                    conn.close()
                    
                    # Empty the uploaded_images/ directory of any leftover files
                    for file_name in os.listdir(IMAGE_DIR):
                        file_path = os.path.join(IMAGE_DIR, file_name)
                        if os.path.isfile(file_path):
                            try:
                                os.remove(file_path)
                            except Exception as e:
                                pass
                    
                    st.success("Database berhasil di-reset!")
                    time.sleep(1)
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal melakukan reset database: {e}")

        st.markdown("---")
        
        # Grid layout for items (Rendered as clean text cards, taking full width)
        for item in db_items:
            # Custom CSS styled card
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
            
            # Delete specific item option
            if st.button(f"Hapus {item['id']}", key=f"del_{item['id']}"):
                try:
                    # Execute DELETE query in SQLite
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM lost_items WHERE id = ?", (item['id'],))
                    conn.commit()
                    conn.close()
                    
                    st.success(f"Laporan {item['id']} berhasil dihapus!")
                    time.sleep(1)
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal menghapus item dari database: {e}")
                
            st.markdown("<br>", unsafe_allow_html=True)
