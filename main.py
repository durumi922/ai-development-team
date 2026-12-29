
# =====================================
# AI Development Team - Version 0.3 개발 에이전트에 실제 LLM API를 연결하여 코드 작성을 함.
# =====================================

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()


# 1. Planner Agent
def planner_agent(user_request):
    print("\n[Planner] AI가 개발 계획을 수립합니다.")

    response = client.responses.create(
        model="gpt-6-luna",
        instructions="""
        너는 소프트웨어 개발팀의 Planner Agent다.

        사용자의 요구사항을 분석하고
        다음 내용을 포함한 개발 계획을 작성해라.

        1. 개발 목표
        2. 필요한 기능
        3. 개발 순서
        4. 사용할 기술

        초보자도 이해할 수 있게 작성해라.
        """,
        input=user_request
    )

    plan = response.output_text

    print("\n[Planner의 계획]")
    print(plan)

    return plan


# 2. Developer Agent
def developer_agent(plan):
    print("\n[Developer] AI가 코드를 작성합니다.")

    response = client.responses.create(
        model="gpt-6-luna",
        instructions="""
        너는 Python 전문 개발자 Developer Agent다.

        Planner가 작성한 개발 계획을 바탕으로
        실행 가능한 Python 코드를 작성해라.

        다음 규칙을 지켜라.

        1. 요구사항에 맞는 코드를 작성한다.
        2. 초보자도 이해할 수 있도록 작성한다.
        3. 코드 외의 설명은 출력하지 않는다.
        4. Markdown 코드 블록(```)을 사용하지 않는다.
        """,
        input=f"다음 개발 계획에 맞춰 코드를 작성해라.\n\n{plan}"
    )

    code = response.output_text

    print("\n[Developer가 작성한 코드]")
    print(code)

    return code


# 3. QA Agent
def qa_agent(code):
    print("\n[QA] 코드를 검증합니다.")

    try:
        compile(code, "<generated_code>", "exec")

        result = {
            "passed": True,
            "message": "Python 문법 검사를 통과했습니다."
        }

    except SyntaxError as error:
        result = {
            "passed": False,
            "message": str(error)
        }

    return result


# 4. Manager Agent
def manager_agent(user_request):
    print("===== AI 개발팀 작업 시작 =====")

    plan = planner_agent(user_request)

    code = developer_agent(plan)

    qa_result = qa_agent(code)

    print("\n===== 최종 결과 =====")
    print("QA 결과:", qa_result["message"])
    print("\n작성된 코드:")
    print(code)


# 프로그램 실행
if __name__ == "__main__":
    request = "두 숫자를 입력받아 더하는 계산기 만들기"

    manager_agent(request)
