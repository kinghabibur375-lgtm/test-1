from .registry import tool
from sympy import sympify

@tool(name="math.solve", description="Safely evaluate math expressions (algebra, arithmetic, calculus).")
def math_solve(args: dict):
    expr = args.get("expr")
    if not expr:
        return {"error":"expr required"}
    try:
        result = sympify(expr).evalf()
        return {"input": expr, "result": str(result)}
    except Exception as e:
        return {"error": str(e)}
