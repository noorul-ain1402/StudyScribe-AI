# StudyScribe-AI 🎓

An AI-powered YouTube-to-Notes application that converts YouTube video content into structured, easy-to-understand study notes using Google's Gemini AI.

## 🌟 Features

- **YouTube URL Support:** Enter a YouTube video link to get started.
- **Transcript Extraction:** Retrieves video transcripts using the Supadata API.
- **AI-Powered Notes:** Uses Google Gemini to generate organized and readable notes.
- **Long Video Support:** Handles transcript processing for longer videos.
- **Download Notes:** Download generated notes as a `.txt` file.
- **Web-Based Application:** Access the application through a deployed Streamlit website.

## 🛠️ Tech Stack

**Language:** Python

**Framework:** Streamlit

**AI Model:** Google Gemini

**APIs:** Supadata API, Gemini API

**Libraries:** Requests, python-dotenv, yt-dlp

**Tools:** VS Code, GitHub, Streamlit Cloud

## ⚙️ How It Works

1. Enter a YouTube video URL.
2. The application extracts the transcript using Supadata.
3. The transcript is processed by Google Gemini.
4. Gemini generates structured study notes.
5. View and download your notes as a text file.

## 🚀 Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/noorul-ain1402/StudyScribe-AI.git
```

### 2. Navigate into the project

```bash
cd StudyScribe-AI
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API keys

Create a `.env` file in the project directory:

```env
GEMINI_API_KEY=your_gemini_api_key
SUPADATA_API_KEY=your_supadata_api_key
```

Never upload your `.env` file or expose your API keys.

### 5. Run the application

```bash
streamlit run app.py
```

## 🌐 Live Demo

[Try StudyScribe-AI](https://studyscribe-aigit-clzytwyijxnznadhm5b2nd.streamlit.app/)

## 📚 Learning Outcomes

Through this project, I gained practical experience in:

- Building AI-powered applications using Python.
- Integrating third-party APIs.
- Working with Google Gemini for AI-generated content.
- Extracting and processing YouTube transcripts.
- Handling API errors and response processing.
- Deploying web applications using Streamlit Cloud.
- Managing project versions using Git and GitHub.

[GitHub](https://github.com/noorul-ain1402)
