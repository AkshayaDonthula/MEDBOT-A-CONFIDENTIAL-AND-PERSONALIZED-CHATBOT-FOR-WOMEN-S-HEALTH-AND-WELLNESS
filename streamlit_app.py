import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/chat"

st.set_page_config(
    page_title="MediBot FemmeCare",
    page_icon="💊",
    layout="centered"
)

st.title("💊 MediBot FemmeCare")
st.caption("AI-powered health awareness chatbot (educational use only)")

query = st.text_area(
    "Describe your health concern:",
    placeholder="Example: I have headache and mild fever",
    height=120
)

if st.button("Get Guidance"):
    if not query.strip():
        st.warning("Please enter a health query.")
    else:
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    API_URL,
                    json={"query": query},
                    timeout=120
                )

                if response.status_code != 200:
                    st.error("Backend error. Please try again.")
                else:
                    data = response.json()

                    # ✅ Answer
                    st.subheader("🩺 General Guidance")
                    st.write(data.get("answer", ""))

                    # ✅ YouTube Videos
                    videos = data.get("youtube_videos", [])
                    if videos:
                        st.subheader("📺 Educational Videos")
                        for vid in videos:
                            video_url = f"https://www.youtube.com/watch?v={vid['video_id']}"
                            st.markdown(f"- [{vid['title']}]({video_url})")

                    # ✅ Disclaimer
                    st.divider()
                    st.caption(data.get("disclaimer", ""))

            except Exception as e:
                st.error(f"Error connecting to backend: {e}")
