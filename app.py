# app.py
import streamlit as st
import sqlite3
from datetime import datetime, date
import os, uuid
from PIL import Image
import io

# -----------------------
# Config & DB init
# -----------------------
st.set_page_config(
    page_title="CutieNotes 💖",
    page_icon="💌",
    layout="centered"
)

DB_DIR = "data"
DB_PATH = os.path.join(DB_DIR, "cutie.db")
os.makedirs(DB_DIR, exist_ok=True)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY,
            title TEXT,
            content TEXT,
            mood TEXT,
            image_path TEXT,
            created_at TEXT
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY,
            text TEXT,
            done INTEGER,
            created_at TEXT
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY,
            label TEXT,
            date TEXT,
            created_at TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# -----------------------
# DB helpers
# -----------------------
def save_image_file(uploaded_file):
    if uploaded_file is None:
        return None
    bytes_data = uploaded_file.getvalue()
    ext = uploaded_file.type.split("/")[-1] if uploaded_file.type else "png"
    filename = f"{uuid.uuid4().hex}.{ext}"
    path = os.path.join(DB_DIR, filename)
    with open(path, "wb") as f:
        f.write(bytes_data)
    return path

def add_note(title, content, mood, uploaded_file):
    path = save_image_file(uploaded_file)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO notes (title, content, mood, image_path, created_at) VALUES (?, ?, ?, ?, ?)",
        (title, content, mood, path, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()

def get_notes():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, title, content, mood, image_path, created_at FROM notes ORDER BY created_at DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def delete_note(note_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT image_path FROM notes WHERE id=?", (note_id,))
    row = c.fetchone()
    if row and row[0]:
        try:
            os.remove(row[0])
        except Exception:
            pass
    c.execute("DELETE FROM notes WHERE id=?", (note_id,))
    conn.commit()
    conn.close()

def update_note(note_id, title, content, mood):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE notes SET title=?, content=?, mood=? WHERE id=?", (title, content, mood, note_id))
    conn.commit()
    conn.close()

# Todos
def add_todo(text):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO todos (text, done, created_at) VALUES (?, ?, ?)", (text, 0, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_todos():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, text, done FROM todos ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def set_todo_done(todo_id, done):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE todos SET done=? WHERE id=?", (1 if done else 0, todo_id))
    conn.commit()
    conn.close()

def delete_todo(todo_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM todos WHERE id=?", (todo_id,))
    conn.commit()
    conn.close()

# Events (countdown)
def add_event(label, date_str):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO events (label, date, created_at) VALUES (?, ?, ?)", (label, date_str, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_events():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, label, date FROM events ORDER BY date")
    rows = c.fetchall()
    conn.close()
    return rows

def delete_event(event_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM events WHERE id=?", (event_id,))
    conn.commit()
    conn.close()

# -----------------------
# Cute CSS
# -----------------------
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600&display=swap');
    html, body, [class*="css"]  {
        font-family: 'Poppins', sans-serif;
        background: linear-gradient(135deg,#fff6fb 0%, #fffdf6 100%);
    }
    .card {
        background: white;
        border-radius: 16px;
        padding: 12px;
        box-shadow: 0 6px 20px rgba(0,0,0,0.06);
        margin-bottom: 12px;
    }
    .note-title { font-weight:600; margin-bottom:6px; }
    .meta { font-size:12px; color:#888; }
    .small { font-size:12px; color:#666; }
    .pink-btn {
        background: linear-gradient(90deg,#ffb3d1,#ffdfec);
        border-radius:10px;
        padding:6px 10px;
        font-weight:600;
    }
    </style>
""", unsafe_allow_html=True)

# -----------------------
# Sidebar & nav
# -----------------------
st.sidebar.markdown("## 💖 CutieNotes")
st.sidebar.write("Tiny app to keep cute notes, todos, and countdowns.")
page = st.sidebar.radio("Go to", ["Write", "Notes", "Todos", "Countdown", "Settings"])

# -----------------------
# Pages
# -----------------------
if page == "Write":
    st.header("Write a sweet note 💌")
    with st.form("note_form", clear_on_submit=True):
        title = st.text_input("Title", max_chars=60)
        content = st.text_area("Your note... (say something nice!)", height=160)
        mood = st.selectbox("Mood", ["😊 Happy", "😍 Loved", "🎉 Celebrating", "😴 Sleepy", "😢 Reflective"])
        uploaded_file = st.file_uploader("Attach a pic or sticker (optional)", type=["png","jpg","jpeg","webp"])
        submitted = st.form_submit_button("Save note 💾")
        if submitted:
            if not title.strip() and not content.strip():
                st.warning("Please add a title or some content.")
            else:
                add_note(title.strip(), content.strip(), mood, uploaded_file)
                st.success("Saved! Your note is snug in the CutieNotes box 💕")
                st.experimental_rerun()

elif page == "Notes":
    st.header("Your notes ✨")
    notes = get_notes()
    if not notes:
        st.info("No notes yet — go to **Write** and add your first cute note! 🌸")
    else:
        for nid, title, content, mood, img_path, created_at in notes:
            created = datetime.fromisoformat(created_at).strftime("%b %d, %Y %H:%M")
            # Card
            st.markdown('<div class="card">', unsafe_allow_html=True)
            cols = st.columns([1,3])
            if img_path and os.path.exists(img_path):
                try:
                    cols[0].image(img_path, use_column_width=True)
                except Exception:
                    cols[0].write("")  # fallback
            else:
                cols[0].write("")
            with cols[1]:
                st.markdown(f'<div class="note-title">{title or "Untitled"}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="meta">{mood} — {created}</div>', unsafe_allow_html=True)
                st.write(content)
                c1, c2, c3 = st.columns([1,1,1])
                if c1.button("Edit", key=f"edit_{nid}"):
                    # show edit fields in expanders
                    with st.expander("Edit this note"):
                        new_title = st.text_input("Title", value=title, key=f"nt_{nid}")
                        new_content = st.text_area("Content", value=content, key=f"nc_{nid}")
                        new_mood = st.selectbox("Mood", ["😊 Happy","😍 Loved","🎉 Celebrating","😴 Sleepy","😢 Reflective"], index=0, key=f"nm_{nid}")
                        if st.button("Save changes", key=f"save_{nid}"):
                            update_note(nid, new_title, new_content, new_mood)
                            st.success("Updated ✨")
                            st.experimental_rerun()
                if c2.button("Delete", key=f"del_{nid}"):
                    delete_note(nid)
                    st.success("Deleted 💔")
                    st.experimental_rerun()
                c3.write("")  # placeholder
            st.markdown('</div>', unsafe_allow_html=True)

elif page == "Todos":
    st.header("Tiny Todo 💫")
    with st.form("todo_form", clear_on_submit=True):
        t = st.text_input("New task", placeholder="Buy flowers for someone special...")
        add = st.form_submit_button("Add task")
        if add:
            if t.strip():
                add_todo(t.strip())
                st.success("Added 🎀")
                st.experimental_rerun()
            else:
                st.warning("Write something first.")

    todos = get_todos()
    if not todos:
        st.info("No todos yet — add a cute task above.")
    else:
        for tid, text, done in todos:
            cols = st.columns([0.06, 0.9, 0.04])
            checked = True if done == 1 else False
            new_state = cols[0].checkbox("", value=checked, key=f"cb_{tid}")
            if new_state != checked:
                set_todo_done(tid, new_state)
                st.experimental_rerun()
            cols[1].write(f"✅ {text}" if new_state else text)
            if cols[2].button("🗑️", key=f"tdel_{tid}"):
                delete_todo(tid)
                st.experimental_rerun()

elif page == "Countdown":
    st.header("Countdowns & special dates 🎈")
    with st.form("event_form", clear_on_submit=True):
        label = st.text_input("Label (eg. Anniversary, Birthday)")
        event_date = st.date_input("Date", min_value=date.today())
        eadd = st.form_submit_button("Add event")
        if eadd:
            if not label.strip():
                st.warning("Please give the event a small label.")
            else:
                add_event(label.strip(), event_date.isoformat())
                st.success("Event added 💝")
                st.experimental_rerun()

    events = get_events()
    if not events:
        st.info("No events yet — add a special date.")
    else:
        today = date.today()
        for eid, label, dstr in events:
            d_obj = date.fromisoformat(dstr)
            days = (d_obj - today).days
            if days > 0:
                st.markdown(f"**{label}** — {d_obj.strftime('%b %d, %Y')} — **{days} days left** 🎉")
            elif days == 0:
                st.markdown(f"**{label}** — **Today!** 🥳")
            else:
                st.markdown(f"**{label}** — {d_obj.strftime('%b %d, %Y')} — {abs(days)} days ago 💭")
            if st.button("Delete", key=f"edel_{eid}"):
                delete_event(eid)
                st.experimental_rerun()

elif page == "Settings":
    st.header("Settings & extras 🛠️")
    st.write("This demo stores data in a local SQLite DB (`/data/cutie.db`) and any uploaded images in `/data/`.")
    st.markdown("**Tips / next steps:**")
    st.markdown("- Add authentication (Streamlit-Auth, Supabase) to make notes private.")
    st.markdown("- Add tagging / search.")
    st.markdown("- Export notes as JSON or PDF for sharing.")
    st.markdown("- Deploy to Streamlit Cloud or Hugging Face Spaces (see README steps).")

# End of file
