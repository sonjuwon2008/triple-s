import streamlit as st
from google import genai
from google.genai.errors import APIError

st.set_page_config(page_title="스포츠 재활 AI 코치", page_icon="🩹")
st.title("🩹 스포츠 재활 AI 코치")

# 📌 1.여기에 배경으로 쓰고 싶은 인터넷 사진 주소(URL)를 넣으세요!
BACKGROUND_IMAGE = "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT2tR4zxIRjGfKcKeThfDZTZD2whm8euhWJxnCbRRZkLY7xlwAdoudgYGmR&s=10" 

# 📌 2. 유저와 AI 프로필 이미지 주소
USER_IMAGE = "https://mblogthumb-phinf.pstatic.net/MjAxNzA2MTlfMTY5/MDAxNDk3ODgzNTc4NDgy.-4gM4TqVvsQ3W6s75rd4nMj9XGk7gaLSYaBgrB-vUcgg.eOzscGfvzXeY0KDmcB-R6MDZgbsx28JqI7lWewMyJ70g.JPEG.hammaman/Tom-no6.jpg?type=w800"
AI_IMAGE = "https://an2-img.amz.wtchn.net/image/v2/ABqt0usvAEXZ0V6PqlS2hw.webp?jwt=ZXlKaGJHY2lPaUpJVXpJMU5pSjkuZXlKdmNIUnpJanBiSW1SZk5Ea3dlRGN3TUhFNE1DSmRMQ0p3SWpvaUwzWXhMMkZzWlRad1puUnpNWGgwZDJScVpYWXplR1V6SW4wLnBLNTV1MDM5QW1ZTDJ3ZXNTXzlNMEdVYlBkRFJLLWhMQTRnemZmMlI3QU0="

# --- 🎨 배경 사진 및 디자인 설정 (CSS) ---
st.markdown(
    f"""
    <style>
    /* 전체 화면에 배경 사진 넣고 고정하기 */
    .stApp {{
        background-image: url("{BACKGROUND_IMAGE}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}
    
    /* 글씨가 배경에 묻혀서 안 보이지 않도록 채팅창 배경을 반투명하게 만들기 */
    .stChatMessage {{
        background-color: rgba(255, 255, 255, 0.85) !not;
        border-radius: 10px;
        padding: 10px;
        margin-bottom: 10px;
    }}
    
    /* 제목 글씨가 잘 보이도록 배경에 그림자 넣기 */
    h1 {{
        color: white !important;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.7);
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# --- 이하 작동 코드는 동일 ---
try:
    api_key = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)
except Exception:
    st.error("🚨 API 키를 찾을 수 없습니다. 스트림릿 Secrets 설정을 확인해주세요!")
    st.stop()

SYSTEM_PROMPT = """
너는 오직 '스포츠 재활 및 부상 관리'만 안내하는 전문 AI 코치야.
[핵심 규칙] 스포츠/재활/통증 외의 주제는 무조건 단호하게 거절해라.
"""

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    avatar_img = USER_IMAGE if message["role"] == "user" else AI_IMAGE
    with st.chat_message(message["role"], avatar=avatar_img):
        st.markdown(message["content"])

if prompt := st.chat_input("증상이나 질문을 입력하세요"):
    with st.chat_message("user", avatar=USER_IMAGE):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    try:
        chat_session = client.chats.create(
            model="gemini-3.5-flash",
            config={"system_instruction": SYSTEM_PROMPT},
        )
        response = chat_session.send_message(prompt)

        with st.chat_message("assistant", avatar=AI_IMAGE):
            st.markdown(response.text)
        st.session_state.messages.append({"role": "assistant", "content": response.text})

    except APIError as e:
        with st.chat_message("assistant", avatar=AI_IMAGE):
            st.error(f"구글 서버 인증 거절 (에러 내용: {e})")
    except Exception as e:
        with st.chat_message("assistant", avatar=AI_IMAGE):
            st.error(f"오류가 발생했습니다: {e}")
