import ast
import re
from decimal import Decimal, DecimalException, localcontext


_QUESTION_PREFIX = re.compile(
    r"^(?:(?:what is|calculate|compute|evaluate|solve|how much is)\s+)",
    re.IGNORECASE,
)
_ALLOWED_EXPRESSION = re.compile(r"[0-9eE.+\-*/()% \t]+")


def extract_arithmetic_expression(text: str) -> str | None:
    if len(text) > 160:
        return None

    expression = _QUESTION_PREFIX.sub("", text.strip())
    expression = expression.rstrip("?.! \t")
    expression = expression.replace("×", "*").replace("÷", "/")
    expression = re.sub(r"\b(multiplied by|times)\b", "*", expression)
    expression = re.sub(r"\b(divided by|divide by)\b", "/", expression)
    expression = re.sub(r"\bplus\b", "+", expression)
    expression = re.sub(r"\bminus\b", "-", expression)

    if not expression or not _ALLOWED_EXPRESSION.fullmatch(expression):
        return None
    if not re.search(r"[+\-*/%]", expression):
        return None

    return expression


def calculate_arithmetic_question(text: str) -> str | None:
    expression = extract_arithmetic_expression(text)
    if expression is None:
        return None

    try:
        tree = ast.parse(expression, mode="eval")
        if sum(1 for _ in ast.walk(tree)) > 80:
            return None

        with localcontext() as context:
            context.prec = 80
            result = _evaluate(tree.body)
    except (SyntaxError, DecimalException, ArithmeticError, ValueError):
        return None

    if not result.is_finite() or abs(result) > Decimal("1e100"):
        return None

    if result == result.to_integral_value():
        return format(result, ",.0f")

    return format(result.normalize(), ",f")


def _evaluate(node: ast.expr) -> Decimal:
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return Decimal(str(node.value))

    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        operand = _evaluate(node.operand)
        return operand if isinstance(node.op, ast.UAdd) else -operand

    if not isinstance(node, ast.BinOp):
        raise ValueError("Only arithmetic expressions are supported.")

    left = _evaluate(node.left)
    right = _evaluate(node.right)

    if isinstance(node.op, ast.Add):
        result = left + right
    elif isinstance(node.op, ast.Sub):
        result = left - right
    elif isinstance(node.op, ast.Mult):
        result = left * right
    elif isinstance(node.op, ast.Div):
        result = left / right
    elif isinstance(node.op, ast.FloorDiv):
        result = left // right
    elif isinstance(node.op, ast.Mod):
        result = left % right
    elif isinstance(node.op, ast.Pow):
        if right != right.to_integral_value() or abs(right) > 100:
            raise ValueError("Exponent is outside the supported range.")
        result = left ** int(right)
    else:
        raise ValueError("Only basic arithmetic operators are supported.")

    if not result.is_finite() or abs(result) > Decimal("1e100"):
        raise ValueError("Arithmetic result is outside the supported range.")
    return result
