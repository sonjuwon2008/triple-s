import streamlit as st
from google import genai

st.title("🏃‍♂️ 스포츠 재활 AI 코치")

# API 키 가져오기 (스트림릿 설정에서 넣을 값)
api_key = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=api_key)

SYSTEM_PROMPT = """
너는 오직 '스포츠 재활 및 부상 관리'만 안내하는 전문 AI 코치야.
[핵심 규칙] 스포츠/재활/통증 외의 주제는 무조건 단호하게 거절해라.
"""

# 대화 기록 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []

# 기존 대화 보여주기
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 유저 입력창
if prompt := st.chat_input("증상이나 질문을 입력하세요"):
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Gemini 답변 받기
    chat_session = client.chats.create(
        model="gemini-3.5-flash",
        config={"system_instruction": SYSTEM_PROMPT},
    )
    response = chat_session.send_message(prompt)

    with st.chat_message("assistant"):
        st.markdown(response.text)
    st.session_state.messages.append({"role": "assistant", "content": response.text})
