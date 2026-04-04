import re
from youtube_transcript_api import YouTubeTranscriptApi
from deep_translator import GoogleTranslator

def extract_video_id(url: str):
    patterns = [
        r"(?:v=|\/)([0-9A-Za-z_-]{11})",
        r"youtu\.be\/([0-9A-Za-z_-]{11})",
    ]
    for p in patterns:
        match = re.search(p, url)
        if match:
            return match.group(1)
    return None

def fetch_transcript(video_id: str):
    api = YouTubeTranscriptApi()
    transcript_list = api.list(video_id)

    try:
        transcript = transcript_list.find_transcript(['en'])
    except:
        transcript = list(transcript_list)[0]

    data = transcript.fetch()
    return " ".join([item.text for item in data])

def translate_text(text: str, target_lang: str):
    lang_map = {
        "English": "en",
        "Hindi": "hi",
        "Telugu": "te",
        "Tamil": "ta",
        "French": "fr",
        "Spanish": "es",
    }

    return GoogleTranslator(
        source='auto',
        target=lang_map[target_lang]
    ).translate(text[:5000])

def summarize_text(text: str):
    sentences = text.split(". ")
    return ". ".join(sentences[:5]) + "..."