
# =====================================
# AI Development Team - Version 0.6 매니저에 State 기능 추가 및 State 출력
# =====================================

from openai import OpenAI
from dotenv import load_dotenv

import subprocess
import sys

load_dotenv()

client = OpenAI()


# 1. Planner Agent
def planner_agent(user_request):
    print("\n[Planner] AI가 개발 계획을 수립합니다.")

    response = client.responses.create(
        model="gpt-6-luna",
        instructions="""
        너는 python 개발팀의 Planner Agent다.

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
def developer_agent(plan, feedback=None):
    print("\n[Developer] AI가 코드를 작성합니다.")

    if feedback:
        task = f"""
        이전 코드가 QA 검증에서 실패했다.

        QA 검토 결과:
        {feedback}

        위 문제를 해결하도록 코드를 수정해라.
        """
    else:
        task = "개발 계획에 맞춰 새로운 Python 코드를 작성해라."

    response = client.responses.create(
        model="gpt-6-luna",
        instructions="""
        너는 Python 전문 Developer Agent다.

        개발 계획과 QA 피드백을 바탕으로
        실행 가능한 코드를 작성해라.

        다음 규칙을 지켜라.

        1. 요구사항에 맞는 코드를 작성한다.
        2. 초보자도 이해할 수 있도록 작성한다.
        3. 코드 외의 설명은 출력하지 않는다.
        4. Markdown 코드 블록(```)을 사용하지 않는다.
        """,
        input=f"""
        개발 계획:
        {plan}

        작업:
        {task}
        """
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
        너는 Python 전문 QA Agent다.

        다음 항목을 검토해라.
        1. 문법 및 논리적 오류
        2. 예외 발생 가능성
        3. 요구사항 충족 여부

        문제가 있다면 구체적인 수정 방법을 제시해라.
        마지막 줄에는 반드시 PASS 또는 FAIL을 출력해라.
        """,
        input=f"다음 Python 코드를 검토해라.\n\n{code}"
    )

    review = response.output_text
    print("\n[QA - AI 코드 리뷰]")
    print(review)

    # 2. Python 문법 검사
    try:
        compile(code, "<generated_code>", "exec")
        print("\n[문법 검사] 통과!")

    except SyntaxError as error:
        return {
            "passed": False,
            "message": f"문법 오류: {error}",
            "review": review
        }

    # 3. 실제 실행 테스트
    try:
        result = subprocess.run(
            [sys.executable, "-c", code],
            input="3\n5\n",
            capture_output=True,
            text=True,
            timeout=5
        )

        if result.returncode != 0:
            raise RuntimeError(result.stderr)

        print("[실행 테스트] 통과!")
        print("실행 결과:", result.stdout)

    except Exception as error:
        return {
            "passed": False,
            "message": f"실행 오류: {error}",
            "review": review
        }

    # 4. AI 리뷰 결과 확인
    if review.strip().splitlines()[-1].strip() != "PASS":
        return {
            "passed": False,
            "message": "AI 코드 리뷰에서 문제가 발견되었습니다.",
            "review": review
        }

    return {
        "passed": True,
        "message": "AI 코드 리뷰 및 Python 실행 테스트 통과",
        "review": review
    }




# 4. Manager Agent
def manager_agent(user_request):
    print("===== AI 개발팀 작업 시작 =====")

    # 1. 공유 상태(State) 생성
    state = {
        "user_request": user_request,
        "plan": None,
        "code": None,
        "feedback": None,
        "qa_result": None,
        "attempt": 0,
        "status": "진행 중",
        "history": []
    }

    # 2. Planner 실행 및 결과 저장
    state["plan"] = planner_agent(state["user_request"])

    # 3. 최대 3회 개발 및 검증
    for attempt in range(1, 4):

        state["attempt"] = attempt

        print(f"\n===== 개발 시도 {attempt}/3 =====")

        # Developer 실행
        state["code"] = developer_agent(
            state["plan"],
            state["feedback"]
        )

        # QA 실행
        state["qa_result"] = qa_agent(state["code"])

        print("\n[QA 최종 결과]")
        print(state["qa_result"]["message"])

        # 작업 기록 저장
        state["history"].append({
            "attempt": attempt,
            "code": state["code"],
            "qa_result": state["qa_result"]
        })

        # QA 통과
        if state["qa_result"]["passed"]:
            state["status"] = "완료"
            print("\n[Manager] 개발 완료!")
            break

        # QA 실패
        print("\n[Manager] QA 실패! 수정 요청합니다.")

        state["feedback"] = state["qa_result"]["message"]

        if state["qa_result"].get("review"):
            state["feedback"] += (
                "\n\nAI 코드 리뷰:\n"
                + state["qa_result"]["review"]
            )

    else:
        state["status"] = "실패"
        print("\n[Manager] 최대 시도 횟수 초과!")

    # 4. 최종 상태 출력
    print("\n===== 최종 결과 =====")
    print("진행 상태:", state["status"])
    print("시도 횟수:", state["attempt"])
    print("QA 통과 여부:", state["qa_result"]["passed"])
    print("\n최종 코드:")
    print(state["code"])

    return state




# 프로그램 실행
if __name__ == "__main__":
    request = "두 숫자를 입력받아 더하는 계산기 만들기"

    # Manager 실행 후 최종 State 받기
    result = manager_agent(request)

    # State 출력
    print("\n===== 최종 State =====")
    print(result)

    # 작업 이력 출력
    print("\n===== 작업 이력 =====")

    for item in result["history"]:
        print(f"\n개발 시도: {item['attempt']}")
        print("QA 결과:", item["qa_result"]["message"])