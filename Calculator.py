import ast
import operator
import math
from typing import Any, Dict, Optional

# عملگرهای باینری مجاز
_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

# عملگرهای یونیاری مجاز
_UNARY_OPS = {
    ast.UAdd: lambda x: x,
    ast.USub: operator.neg,
}

# توابع و ثابت‌های مجاز از math
_ALLOWED_MATH_NAMES = {name: getattr(math, name) for name in dir(math) if not name.startswith("_")}
# دسترسی سادهٔ به توابع پرکاربرد پایتون هم اضافه می‌کنیم
_EXTRA_ALLOWED = {"abs": abs, "pow": pow}
_ALLOWED_NAMES_BASE = {**_ALLOWED_MATH_NAMES, **_EXTRA_ALLOWED}

class _Evaluator(ast.NodeVisitor):
    def __init__(self, names: Dict[str, Any]):
        # names شامل ثابت‌ها/توابع مجاز و متغیرهایی است که کاربر داده
        self.names = names

    def visit(self, node):
        if isinstance(node, ast.Expression):
            return self.visit(node.body)
        return super().visit(node)

    def visit_BinOp(self, node):
        op_type = type(node.op)
        if op_type not in _BIN_OPS:
            raise ValueError(f"Binary operator {op_type.__name__} not allowed")
        left = self.visit(node.left)
        right = self.visit(node.right)
        return _BIN_OPS[op_type](left, right)

    def visit_UnaryOp(self, node):
        op_type = type(node.op)
        if op_type not in _UNARY_OPS:
            raise ValueError(f"Unary operator {op_type.__name__} not allowed")
        operand = self.visit(node.operand)
        return _UNARY_OPS[op_type](operand)

    def visit_Call(self, node):
        # فقط فراخوانی‌هایی از نوع name(arg, ...) مجاز است
        if not isinstance(node.func, ast.Name):
            raise ValueError("Only direct function calls allowed (no attribute or lambda calls)")
        func_name = node.func.id
        if func_name not in self.names or not callable(self.names[func_name]):
            raise ValueError(f"Function '{func_name}' is not allowed")
        args = [self.visit(a) for a in node.args]
        # نادیده گرفتن kwargs برای سادگی و ایمنی
        return self.names[func_name](*args)

    def visit_Name(self, node):
        # اگر نام متغیر/ثابتی هست که مجاز است، مقدارش را برگردان
        if node.id in self.names:
            val = self.names[node.id]
            # اگر نام به تابع اشاره دارد، اجازهٔ استفادهٔ بدون پرانتز را نمی‌دهیم
            if callable(val):
                raise ValueError(f"Name '{node.id}' is a function; call it with parentheses")
            if isinstance(val, (int, float)):
                return val
            raise ValueError(f"Name '{node.id}' is not a numeric value")
        raise ValueError(f"Name '{node.id}' is not allowed")

    def visit_Constant(self, node):
        # برای پایتون 3.8+ : اعداد را قبول کن
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Only numeric constants are allowed")

    def visit_Num(self, node):  # compatibility برای پایتون <3.8
        return node.n

    def generic_visit(self, node):
        raise ValueError(f"Invalid or disallowed expression element: {type(node).__name__}")


def evaluate_expression(expr: str, variables: Optional[Dict[str, float]] = None) -> float:
    """
    عبارت ریاضی `expr` را به صورت امن ارزیابی می‌کند.
    - expr: رشتهٔ حاوی عبارت (مثلاً "2*sin(pi/4) + x/3")
    - variables: دیکشنری نام->مقدار برای متغیرها (مثلاً {"x": 3.5})
    بازگرداندنی: مقدار عددی (int یا float).
    در صورت عبارت نامعتبر یا تلاش اجرای کد غیرمجاز، ValueError پرتاب می‌شود.
    """
    if variables is None:
        variables = {}

    # ترکیب نام‌های مجاز: توابع/ثوابت math + متغیرهای ارائه‌شده
    allowed = dict(_ALLOWED_NAMES_BASE)
    # متغیرها می‌توانند مقادیر int/float باشند
    for k, v in variables.items():
        if not isinstance(k, str):
            raise ValueError("Variable names must be strings")
        if not isinstance(v, (int, float)):
            raise ValueError(f"Variable '{k}' must be int or float")
        allowed[k] = v

    try:
        parsed = ast.parse(expr, mode="eval")
    except SyntaxError as e:
        raise ValueError(f"Syntax error in expression: {e}")

    evaluator = _Evaluator(allowed)
    result = evaluator.visit(parsed)
    return result