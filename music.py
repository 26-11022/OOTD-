import streamlit as st
from openai import OpenAI
from PIL import Image
import io
import base64

# 1. 페이지 설정 및 제목
st.set_page_config(page_title="OOTD Music Matcher", page_icon="🎵")
st.title("🎵 OOTD Music Matcher")
st.subheader("오늘의 착장을 올리면 어울리는 음악을 추천해드려요!")

# 2. API 키 설정 (보안을 위해 실제 배포 시에는 st.secrets 사용 권장)
# sidebar에서 직접 입력받거나 환경변수로 설정 가능
api_key = st.sidebar.text_input("OpenAI API Key", type="password")

def encode_image(image):
    """이미지를 base64로 인코딩하는 함수"""
    buffered = io.BytesIO()
    image.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode('utf-8')

# 3. 사진 업로드 섹션
uploaded_file = st.file_uploader("당신의 오늘 코디 사진을 올려주세요!", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # 사진 미리보기
    image = Image.open(uploaded_file)
    st.image(image, caption='오늘의 코디!', use_container_width=True)
    
    if st.button("내 코디에 맞는 음악 찾기"):
        if not api_key:
            st.error("API 키를 입력해주세요!")
        else:
            try:
                with st.spinner("AI가 당신의 스타일을 분석 중입니다..."):
                    client = OpenAI(api_key=api_key)
                    base64_image = encode_image(image)

                    # 4. AI에게 이미지 분석 및 음악 추천 요청
                    response = client.chat.completions.create(
                        model="gpt-4o", # 이미지를 분석할 수 있는 모델
                        messages=[
                            {
                                "role": "user",
                                "content": [
                                    {"type": "text", "text": "이 사진의 패션 스타일(색상, 분위기, 아이템 등)을 분석하고, 이 스타일과 가장 잘 어울리는 음악 3곡을 아티스트와 제목 조합으로 추천해줘. 각 곡마다 추천 이유도 간단히 설명해줘. 한국어로 답변해줘."},
                                    {
                                        "type": "image_url",
                                        "image_url": {
                                            "url": f"data:image/jpeg;base64,{base64_image}"
                                        }
                                    },
                                ],
                            }
                        ],
                        max_tokens=500,
                    )

                    # 5. 결과 출력
                    result = response.choices[0].message.content
                    st.success("분석 완료!")
                    st.markdown("---")
                    st.markdown("### 🎧 추천 플레이리스트")
                    st.write(result)
                    
            except Exception as e:
                st.error(f"오류가 발생했습니다: {e}")

else:
    st.info("왼쪽 사이드바에 API 키를 입력하고 사진을 업로드해 보세요.")
