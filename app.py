import streamlit as st
from google import genai
from google.genai.errors import APIError

st.set_page_config(page_title="스포츠 재활 AI 코치", page_icon="🩹")
st.title("🩹 스포츠 재활 AI 코치")

# 📌 1. 배경 사진 주소
BACKGROUND_IMAGE = "https://chatgpt.com/backend-api/estuary/content?id=file_0000000040047209947e10635be203c5&ts=495532&p=fs&cid=1&sig=9f2ad63760c5f42b1702955efbbc9f09c98cbf0f76c95af09bdbcf2510d2c4bc&v=0" 

# 📌 2. 유저와 AI 프로필 이미지 주소
USER_IMAGE = "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQFrS_Ku4JhnrrKhFd_Nj1i0gf52gK7F9V9-yvTuZ60HxFdKrsudZ6HILkL&s=10"
AI_IMAGE = "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT2tR4zxIRjGfKcKeThfDZTZD2whm8euhWJxnCbRRZkLY7xlwAdoudgYGmR&s=10"

# --- 🎨 배경 사진 및 글자 디자인 설정 (CSS) ---
st.markdown(
    f"""
    <style>
    /* 전체 화면 배경 설정 */
    .stApp {{
        background-image: url("{BACKGROUND_IMAGE}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}
    
    /* 1. 채팅창 내부의 모든 일반 텍스트를 하얗고 굵게 변경 */
    .stChatMessage p, .stChatMessage li, .stChatMessage span {{
        color: #ffffff !important;
        font-weight: 700 !important; /* 글씨 굵게 */
        text-shadow: 1px 1px 3px rgba(0, 0, 0, 0.9); /* 글씨 뒤 검은 그림자 효과 강화 */
    }}

    /* 2. 질문/답변 박스 자체를 약간 반투명하고 어둡게 만들어 글씨가 돋보이게 처리 */
    .stChatMessage {{
        background-color: rgba(0, 0, 0, 0.4) !important; /* 반투명 검은색 배경 */
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 10px;
        padding: 12px;
        margin-bottom: 10px;
    }}
    
    /* 메인 제목 스타일 */
    h1 {{
        color: white !important;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.8);
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# --- 🛠️ 작동 기능 코드 ---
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

# 기존 대화 보여주기
for message in st.session_state.messages:
    avatar_img = USER_IMAGE if message["role"] == "user" else AI_IMAGE
    with st.chat_message(message["role"], avatar=avatar_img):
        st.markdown(message["content"])

# 사용자 입력 처리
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
