
# =====================================
# AI Development Team - Version 0.4 QA 에이전트에 실제 LLM API를 연결하여 코드 리뷰와 실행 테스트를 함.
# =====================================

from openai import OpenAI
from dotenv import load_dotenv

import subprocess
import tempfile
import os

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
    print("\n[QA] AI가 코드를 검토합니다.")

    # 1. AI 코드 리뷰
    response = client.responses.create(
        model="gpt-6-luna",
        instructions="""
        너는 범용 소프트웨어 QA Agent다.

        코드의 언어와 실행 환경을 파악하고 다음을 검토해라.
        1. 문법 및 구조적 오류
        2. 논리적 오류와 예외 발생 가능성
        3. 요구사항 충족 여부
        4. 실행 및 테스트 방법

        문제가 없다면 마지막 줄에 PASS,
        수정이 필요하다면 마지막 줄에 FAIL을 출력해라.
        """,
        input=f"다음 코드를 검토해라.\n\n{code}"
    )

    review = response.output_text
    print("\n[QA - AI 코드 리뷰]")
    print(review)

    if not review.strip().splitlines()[-1].strip() in ("PASS", "FAIL"):
        return {"passed": False, "message": "AI 판정 형식 오류"}

    if review.strip().splitlines()[-1].strip() == "FAIL":
        return {"passed": False, "message": "AI 코드 리뷰 실패", "review": review}

    # 2. Python 실행 검증
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".py",
            encoding="utf-8",
            delete=False
        ) as file:
            file.write(code)
            file_path = file.name

        result = subprocess.run(
            ["python", "-m", "py_compile", file_path],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode != 0:
            raise RuntimeError(result.stderr)

        print("\n[Python 문법 검사] 통과!")

        # 웹 서버 형태인지 확인
        if "HTTPServer" in code:
            print("[실행 테스트] 웹 서버 코드는 별도의 브라우저 테스트가 필요합니다.")
        else:
            execution = subprocess.run(
                ["python", file_path],
                capture_output=True,
                text=True,
                timeout=5
            )

            if execution.returncode != 0:
                raise RuntimeError(execution.stderr)

            print("[실행 테스트] 통과!")

        return {
            "passed": True,
            "message": "AI 코드 리뷰 및 실행 검증 통과",
            "review": review
        }

    except Exception as error:
        return {
            "passed": False,
            "message": f"실행 검증 실패: {error}",
            "review": review
        }

    finally:
        if "file_path" in locals() and os.path.exists(file_path):
            os.remove(file_path)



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
