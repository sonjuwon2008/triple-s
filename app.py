import streamlit as st
from google import genai
from google.genai.errors import APIError

st.set_page_config(page_title="스포츠 재활 AI 코치", page_icon="🏥")
st.title("🏥 스포츠 재활 AI 코치")

# 📌 1. 여기에 원하는 이미지 주소(URL)를 넣으세요!
# 인터넷에 있는 이미지 우클릭 -> '이미지 주소 복사'한 링크를 넣으면 됩니다.
USER_IMAGE = "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT2tR4zxIRjGfKcKeThfDZTZD2whm8euhWJxnCbRRZkLY7xlwAdoudgYGmR&s=10"  # 예시 유저 아이콘
AI_IMAGE = "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT2tR4zxIRjGfKcKeThfDZTZD2whm8euhWJxnCbRRZkLY7xlwAdoudgYGmR&s=10"  # 예시 AI 코치 아이콘

try:
    api_key = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)
except Exception:
    st.error(
        "🚨 API 키를 찾을 수 없습니다. 스트림릿 Secrets 설정을 확인해주세요!"
    )
    st.stop()

SYSTEM_PROMPT = """
너는 오직 '스포츠 재활 및 부상 관리'만 안내하는 전문 AI 코치야.
[핵심 규칙] 스포츠/재활/통증 외의 주제는 무조건 단호하게 거절해라.
"""

if "messages" not in st.session_state:
    st.session_state.messages = []

# 기존 대화 보여주기 (설정한 이미지 반영)
for message in st.session_state.messages:
    avatar_img = USER_IMAGE if message["role"] == "user" else AI_IMAGE
    with st.chat_message(message["role"], avatar=avatar_img):
        st.markdown(message["content"])

# 유저 입력창
if prompt := st.chat_input("증상이나 질문을 입력하세요"):
    # 유저 메시지 출력 (유저 이미지 반영)
    with st.chat_message("user", avatar=USER_IMAGE):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    try:
        chat_session = client.chats.create(
            model="gemini-3.5-flash",
            config={"system_instruction": SYSTEM_PROMPT},
        )
        response = chat_session.send_message(prompt)

        # AI 답변 출력 (AI 이미지 반영)
        with st.chat_message("assistant", avatar=AI_IMAGE):
            st.markdown(response.text)
        st.session_state.messages.append(
            {"role": "assistant", "content": response.text}
        )

    except APIError as e:
        with st.chat_message("assistant", avatar=AI_IMAGE):
            st.error(f"구글 서버 인증 거절 (에러 내용: {e})")
    except Exception as e:
        with st.chat_message("assistant", avatar=AI_IMAGE):
            st.error(f"오류가 발생했습니다: {e}")
