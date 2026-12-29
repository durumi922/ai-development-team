
# =====================================
# AI Development Team - Version 0.1
# =====================================

# 1. Planner Agent
def planner_agent(user_request):
    print("\n[Planner] 개발 계획을 수립합니다.")

    plan = {
        "goal": user_request,
        "language": "Python",
        "features": [
            "두 숫자 입력받기",
            "두 숫자 더하기",
            "결과 출력하기"
        ]
    }

    return plan


# 2. Developer Agent
def developer_agent(plan):
    print("\n[Developer] 코드를 작성합니다.")

    print("전달받은 목표:", plan["goal"])

    code = """
def add_numbers(a, b):
    return a + b
"""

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
    print("개발 목표:", plan["goal"])
    print("QA 결과:", qa_result["message"])
    print("\n작성된 코드:")
    print(code)


# 프로그램 실행
if __name__ == "__main__":
    request = "두 숫자를 입력받아 더하는 계산기 만들기"

    manager_agent(request)
