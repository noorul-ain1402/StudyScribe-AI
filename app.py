
import streamlit as st
from youtube_transcript_api import YouTubeTranscriptApi
from google import genai
from dotenv import load_dotenv
from urllib.parse import urlparse, parse_qs
import yt_dlp
import os
import time
import base64
import requests

# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="YouTube to Notes AI",
    page_icon="📚",
    layout="centered"
)

# ----------------------------------
# LOAD API KEY
# ----------------------------------

load_dotenv()

load_dotenv()

api_key = st.secrets.get(
    "GEMINI_API_KEY",
    os.getenv("GEMINI_API_KEY")
)

if not api_key:
    st.error("Gemini API key not found. Check your .env file.")
    st.stop()

client = genai.Client(api_key=api_key)

# ----------------------------------
# LOAD BACKGROUND WALLPAPER
# ----------------------------------

try:
    with open("background.png", "rb") as image_file:
        encoded_image = base64.b64encode(
            image_file.read()
        ).decode()

except FileNotFoundError:
    st.error("background.png not found. Place it beside app.py.")
    st.stop()

# ----------------------------------
# DARK EMERALD THEME + WALLPAPER
# ----------------------------------

st.markdown(f"""
<style>

.stApp {{
    background-color: #101512;
    background-image: url("data:image/png;base64,{encoded_image}");
    background-size: cover;
    background-position: center top;
    background-attachment: fixed;
    background-repeat: no-repeat;
    color: #E8F0EA;
}}

header[data-testid="stHeader"] {{
    background-color: transparent;
}}

.block-container {{
    max-width: 900px;
    padding-top: 3rem;
}}

h1, h2, h3 {{
    color: #E8F0EA !important;
}}

p, label {{
    color: #C5D2C8 !important;
}}

div[data-testid="stTextInput"] input {{
    background-color: #18231C;
    color: #FFFFFF;
    border: 1px solid #315440;
    border-radius: 10px;
}}

.stButton > button,
.stDownloadButton > button {{
    background-color: #16834A;
    color: white;
    border: none;
    border-radius: 9px;
    padding: 0.55rem 1.2rem;
    font-weight: 600;
}}

.stButton > button:hover,
.stDownloadButton > button:hover {{
    background-color: #20A45E;
    color: white;
    border: none;
}}

</style>
""", unsafe_allow_html=True)

# ----------------------------------
# HEADER
# ----------------------------------

st.markdown(
"""
<div style="text-align:center; padding:25px 0 30px 0;">

<div style="color:#20A45E; font-size:14px;
letter-spacing:3px; font-weight:600;">
AI POWERED LEARNING
</div>

<h1 style="font-size:42px; margin:15px 0;
color:#E8F0EA;">
YouTube to Notes
</h1>

<p style="color:#A5B5AA; font-size:17px;">
Turn hours of video into organised study notes.
</p>

</div>
""",
unsafe_allow_html=True
)

st.divider()

# ----------------------------------
# YOUTUBE INPUT
# ----------------------------------

with st.container(border=True):

    st.markdown("### 🎬 Paste YouTube Video URL")

    video_url = st.text_input(
        "YouTube URL",
        placeholder="https://www.youtube.com/watch?v=...",
        label_visibility="collapsed"
    )

    generate_clicked = st.button(
        "✨ Generate Notes",
        use_container_width=True
    )

# ----------------------------------
# GENERATE NOTES
# ----------------------------------

if generate_clicked:

    if not video_url:
        st.warning("Please paste a YouTube URL.")

    else:

        try:

            # ----------------------------------
            # EXTRACT VIDEO ID AND TITLE
            # ----------------------------------

            with st.spinner("Getting video details..."):

                parsed_url = urlparse(video_url)
                video_id = None

                if parsed_url.hostname in [
                    "www.youtube.com",
                    "youtube.com",
                    "m.youtube.com"
                ]:

                    if parsed_url.path == "/watch":
                        video_id = parse_qs(
                            parsed_url.query
                        ).get("v", [None])[0]

                    elif parsed_url.path.startswith("/shorts/"):
                        video_id = parsed_url.path.split("/")[2]

                elif parsed_url.hostname in [
                    "youtu.be",
                    "www.youtu.be"
                ]:

                    video_id = parsed_url.path.lstrip("/").split("/")[0]

                if not video_id:
                    st.error("Invalid YouTube URL.")
                    st.stop()

                # Get video title

                with yt_dlp.YoutubeDL({"quiet": True}) as ydl:

                    info = ydl.extract_info(
                        video_url,
                        download=False
                    )

                    video_title = info["title"]

                # Display video information

                st.markdown(
f"""
<div style="
background:#182B20;
border:1px solid #315440;
border-left:4px solid #20A45E;
border-radius:10px;
padding:18px;
margin:15px 0;
">

<div style="color:#20A45E; font-size:12px;
letter-spacing:2px;">
VIDEO DETECTED
</div>

<div style="color:#E8F0EA; font-size:18px;
font-weight:600; margin-top:8px;">
{video_title}
</div>

</div>
""",
                    unsafe_allow_html=True
                )

            # ----------------------------------
            # EXTRACT TRANSCRIPT
            # ----------------------------------

            with st.spinner("Extracting transcript..."):
                headers = {
                    "x-api-key": st.secrets["SUPADATA_API_KEY"]
                }

                response = requests.get(
                    "https://api.supadata.ai/v1/transcript",
                    headers=headers,
                    params={
                        "url": video_url,
                        "text": "true",
                        "mode": "native"
                    },
                    timeout=60
                )

                response.raise_for_status()
                transcript_data = response.json()

                # Handle longer videos that need background processing
                if "jobId" in transcript_data:
                    job_id = transcript_data["jobId"]

                    for attempt in range(60):
                        time.sleep(3)

                        job_response = requests.get(
                            f"https://api.supadata.ai/v1/transcript/{job_id}",
                            headers=headers,
                            timeout=30
                        )
                        job_response.raise_for_status()
                        transcript_data = job_response.json()

                        if transcript_data.get("status") == "completed":
                            break

                        if transcript_data.get("status") == "failed":
                            raise Exception("Transcript processing failed.")

                    else:
                        raise Exception("Transcript processing timed out.")

                transcript_text = transcript_data.get("content", "")

            if not isinstance(transcript_text, str):
                transcript_text = " ".join(
                    item.get("text", "")
                    for item in transcript_text
                )

            if not transcript_text.strip():
                st.error("No transcript was found for this video.")
                st.stop()

                api = YouTubeTranscriptApi()

                transcript = api.fetch(video_id)

                transcript_text = " ".join(
                    snippet.text for snippet in transcript
                )

            if not transcript_text.strip():
                st.error("No transcript text was found.")
                st.stop()

            # ----------------------------------
            # SPLIT TRANSCRIPT INTO CHUNKS
            # ----------------------------------

            with st.spinner("Gemini is creating your notes..."):

                chunk_size = 10000

                chunks = [
                    transcript_text[i:i + chunk_size]
                    for i in range(0, len(transcript_text), chunk_size)
                ]

                all_notes = []

                # Generate notes for each section

                for index, chunk in enumerate(chunks):

                    prompt = f"""
                    You are an expert study notes assistant.

                    Video Title: {video_title}

                    Create detailed, organised study notes
                    from this section of the transcript.

                    Include:
                    1. Important topics with headings
                    2. Key concepts explained simply
                    3. Important definitions
                    4. Examples and key points

                    Avoid unnecessary repetition.

                    This is section {index + 1} of {len(chunks)}.

                    TRANSCRIPT:
                    {chunk}
                    """

                    for attempt in range(3):

                        try:

                            response = client.models.generate_content(
                                model="gemini-3.5-flash-lite",
                                contents=prompt
                            )

                            if not response.text:
                                raise ValueError(
                                    "Gemini returned an empty response."
                                )

                            all_notes.append(response.text)
                            break

                        except Exception:

                            if attempt < 2:

                                st.warning(
                                    "Gemini is busy. Retrying in 10 seconds..."
                                )

                                time.sleep(10)

                            else:
                                raise

                # ----------------------------------
                # COMBINE ALL SECTION NOTES
                # ----------------------------------

                combined_notes = "\n\n".join(all_notes)

                final_prompt = f"""
                Combine the following section-wise notes
                into one complete, well-organised set
                of study notes.

                Video Title: {video_title}

                Include:
                1. Video title
                2. Short overview
                3. Important topics with headings
                4. Key concepts explained simply
                5. Important definitions
                6. Key takeaways

                Remove repetition but do not remove
                important information.

                SECTION NOTES:
                {combined_notes}
                """

                for attempt in range(3):
                    try:
                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=final_prompt
                        )

                        notes = response.text
                        break

                    except Exception as e:
                        if attempt < 2 and (
                            "503" in str(e) or "UNAVAILABLE" in str(e)
                        ):
                            st.warning(
                                "Gemini is busy. Retrying in 10 seconds..."
                            )
                            time.sleep(10)
                        else:
                            raise

                if not notes:
                    raise ValueError(
                        "Gemini could not generate the final notes."
                    )

            # ----------------------------------
            # DISPLAY STUDY NOTES
            # ----------------------------------

            st.divider()

            st.markdown("## 📖 Your Study Notes")

            st.success("Your notes are ready!")

            with st.container(border=True):
                st.markdown(notes)

            st.divider()

            # ----------------------------------
            # DOWNLOAD NOTES
            # ----------------------------------

            complete_notes = (
                f"VIDEO TITLE: {video_title}\n\n{notes}"
            )

            st.markdown("### 📥 Save your notes")

            st.caption(
                "Keep a copy of your study notes for revision."
            )

            st.download_button(
                label="Download Study Notes",
                data=complete_notes,
                file_name="study_notes.txt",
                mime="text/plain",
                use_container_width=True
            )

        # ----------------------------------
        # FRIENDLY ERROR HANDLING
        # ----------------------------------
        except Exception as e:
            st.error("Something went wrong!")
            st.write("Here is the actual error:")
            st.exception(e)