import time

import streamlit as st
import re
import requests
import json
import uuid

from youtube_transcript_api import YouTubeTranscriptApi
from deep_translator import GoogleTranslator
from gtts import gTTS

# ─────────── PAGE CONFIG ───────────
st.set_page_config(page_title="YT Translator Pro", page_icon="🎬", layout="wide")

# ─────────── SESSION STATE ───────────
if "audio_file" not in st.session_state:
    st.session_state.audio_file = None

if "translated_text" not in st.session_state:
    st.session_state.translated_text = ""

if "history" not in st.session_state:
    st.session_state.history = []


# ─────────── UI STYLE ───────────
st.markdown("""
<style>
.stApp {
    background: radial-gradient(circle at top, #0f172a, #020617);
    color: #e2e8f0;
}

.main-title {
    font-size: 3.5rem;
    font-weight: 800;
    text-align: center;
    background: linear-gradient(90deg, #00f5a0, #00d9f5, #7c3aed);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.subtitle {
    text-align: center;
    color: #94a3b8;
    margin-bottom: 2rem;
}

.card {
    background: rgba(255,255,255,0.05);
    border-radius: 18px;
    padding: 25px;
    margin-bottom: 25px;
    backdrop-filter: blur(12px);
}

.stButton>button {
    background: linear-gradient(135deg, #00f5a0, #00d9f5);
    color: black;
    border-radius: 12px;
    font-weight: bold;
}
st.markdown('<div class="main-title">🎬 YT Translator Pro</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Translate YouTube → Text → Audio 🌍</div>', unsafe_allow_html=True)
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">🎬 YT Translator Pro</div>', unsafe_allow_html=True)
st.markdown("<center>Translate YouTube → Text → Audio 🌍</center><br>", unsafe_allow_html=True)

# ─────────── LANGUAGE FIX (IMPORTANT) ───────────
languages = {
    "English": {"trans": "en", "tts": "en"},
    "Hindi": {"trans": "hi", "tts": "hi"},
    "Telugu": {"trans": "te", "tts": "te"},
    "Tamil": {"trans": "ta", "tts": "ta"},
    "Spanish": {"trans": "es", "tts": "es"},
    "French": {"trans": "fr", "tts": "fr"},
    "German": {"trans": "de", "tts": "de"},
    "Japanese": {"trans": "ja", "tts": "ja"}
}

# ─────────── FUNCTIONS ───────────

def get_video_id(url):
    pattern = r"(?:v=|\/)([0-9A-Za-z_-]{11})"
    match = re.search(pattern, url)
    return match.group(1) if match else None


def get_transcript(video_id):
    try:
        ytt = YouTubeTranscriptApi()
        transcript_list = ytt.list(video_id)

        try:
            transcript = transcript_list.find_transcript(['en'])
        except:
            transcript = list(transcript_list)[0]

        data = transcript.fetch()
        text = " ".join([item.text for item in data])
        return text

    except:
        # Fallback method
        try:
            url = f"https://www.youtube.com/watch?v={video_id}"
            html = requests.get(url).text

            match = re.search(r'"captionTracks":(\[.*?\])', html)

            if not match:
                return "Error: No captions available"

            caption_json = json.loads(match.group(1))
            caption_url = caption_json[0]['baseUrl']

            transcript_data = requests.get(caption_url).text
            texts = re.findall(r'>(.*?)<', transcript_data)

            return " ".join(texts)

        except Exception as e:
            return f"Error: {str(e)}"


def translate_text(text, lang):
    max_chunk = 4000
    chunks = [text[i:i+max_chunk] for i in range(0, len(text), max_chunk)]

    translated_chunks = []
    progress = st.progress(0)

    for i, chunk in enumerate(chunks):
        translated = GoogleTranslator(source='auto', target=lang).translate(chunk)
        translated_chunks.append(translated)
        progress.progress((i + 1) / len(chunks))

    return " ".join(translated_chunks)


def text_to_audio(text, lang):
    try:
        text = text[:2000]  # limit for gTTS

        filename = f"audio_{uuid.uuid4().hex}.mp3"

        tts = gTTS(text=text, lang=lang, slow=False)
        tts.save(filename)

        return filename

    except Exception as e:
        return f"Error: {str(e)}"
    
def generate_bullets(text):
    sentences = text.split(".")
    return "\n".join([f"• {s.strip()}" for s in sentences[:6] if s.strip()])

def simulate_subtitles(text):
    st.subheader("🎞 Live Subtitles")
    placeholder = st.empty()

    words = text.split()

    for i in range(0, min(len(words), 80), 6):
        line = " ".join(words[i:i+6])
        placeholder.markdown(f"### {line}")
        time.sleep(0.4)

# ─────────── INPUT UI ───────────

st.markdown('<div class="card">', unsafe_allow_html=True)

col1, col2 = st.columns([3, 1])

with col1:
    url = st.text_input("🔗 YouTube URL", placeholder="Paste link here...")

with col2:
    lang_name = st.selectbox("🌍 Language", list(languages.keys()))
    lang_trans = languages[lang_name]["trans"]
    lang_tts = languages[lang_name]["tts"]

translate_btn = st.button("🚀 Translate Video")

st.markdown('</div>', unsafe_allow_html=True)

# ─────────── PROCESS ───────────

if translate_btn:

    video_id = get_video_id(url)

    if not video_id:
        st.error("❌ Invalid URL")
    else:
        st.video(f"https://www.youtube.com/watch?v={video_id}")

        with st.spinner("📄 Fetching transcript..."):
            transcript = get_transcript(video_id)

        if transcript.startswith("Error"):
            st.error(transcript)
        else:
            st.success("✅ Transcript Ready")

            st.subheader("📄 Original Transcript")
            st.text_area("", transcript[:3000], height=300)

            with st.spinner("🌍 Translating..."):
                translated = translate_text(transcript, lang_trans)

            st.session_state.translated_text = translated

            st.subheader(f"🌐 Translated ({lang_name})")
            st.text_area("", translated[:3000], height=300)

            st.download_button(
                "⬇ Download Text",
                data=translated,
                file_name="translated.txt"
            )

          # BULLETS
            st.subheader("📌 Key Points")
            bullets = generate_bullets(translated)
            st.text_area("", bullets, height=300)

            # HISTORY
            st.session_state.history.append({
                "url": url,
                "lang": lang_name
            })

# ─────────── AUDIO SECTION ───────────

if st.session_state.translated_text:
    if st.button("🎧 Convert to Audio"):
        with st.spinner("🔊 Generating audio..."):

            audio_file = text_to_audio(st.session_state.translated_text, lang_tts)

            if audio_file.startswith("Error"):
                st.error(audio_file)
            else:
                st.session_state.audio_file = audio_file
    
# ─────────── SHOW AUDIO ───────────

if st.session_state.audio_file:

    st.subheader("🔊 Translated Audio")
    st.audio(st.session_state.audio_file)

    with open(st.session_state.audio_file, "rb") as f:
        st.download_button(
            "⬇ Download Audio",
            f,
            file_name="translated_audio.mp3"
        )


# ───────── HISTORY ─────────
if st.session_state.history:

    st.subheader("🕘 Search History")

    for item in st.session_state.history[::-1]:
        st.write(f"🔗 {item['url']} → {item['lang']}")


 