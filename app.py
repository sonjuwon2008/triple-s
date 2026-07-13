import streamlit as st
from google import genai
from google.genai.errors import APIError

st.set_page_config(page_title="스포츠 재활 AI 코치", page_icon="🏃‍♂️")
st.title("🏃‍♂️ 스포츠 재활 AI 코치")

# 1. API 키 불러오기 및 클라이언트 생성
try:
    # 스트림릿 Secrets에 등록한 값을 그대로 가져옵니다.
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

# 2. 대화 기록 세션 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []

# 3. 화면에 이전 대화 띄우기
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 4. 사용자 입력 처리
if prompt := st.chat_input("증상이나 질문을 입력하세요 (예: 발목을 삐었어요)"):
    # 유저 메시지 표시 및 저장
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # AI 챗 세션 생성 및 답변 요구
    try:
        chat_session = client.chats.create(
            model="gemini-3.5-flash",
            config={"system_instruction": SYSTEM_PROMPT},
        )
        response = chat_session.send_message(prompt)

        # AI 답변 표시 및 저장
        with st.chat_message("assistant"):
            st.markdown(response.text)
        st.session_state.messages.append(
            {"role": "assistant", "content": response.text}
        )

    except APIError as e:
        with st.chat_message("assistant"):
            st.error(
                f"구글 서버에서 인증을 거절했습니다. 입력하신 키 값이 맞는지 확인해주세요. (에러 내용: {e})"
            )
    except Exception as e:
        with st.chat_message("assistant"):
            st.error(f"오류가 발생했습니다: {e}")
