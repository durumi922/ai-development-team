
# 1. 필요한 라이브러리 가져오기
from openai import OpenAI
from dotenv import load_dotenv

# 2. .env 파일의 환경변수 불러오기
load_dotenv()

# 3. OpenAI 클라이언트 생성
client = OpenAI()

# 4. AI에게 요청 보내기
response = client.responses.create(
    model="gpt-6-luna",
    instructions="너는 초보자를 가르치는 Python 선생님이다.",
    input="Python에서 함수가 무엇인지 세 문장으로 설명해 줘."
)

# 5. AI의 답변 출력
print(response.output_text)


print("사용 토큰:", response.usage.total_tokens)
print("입력 토큰:", response.usage.input_tokens)
print("출력 토큰:", response.usage.output_tokens)
