import ast
import math
import operator
import re

from config import SURFACE_RESOLUTION_DEFAULT


_FUNCTIONS = {
    "abs": abs,
    "acos": math.acos,
    "asin": math.asin,
    "atan": math.atan,
    "ceil": math.ceil,
    "cos": math.cos,
    "cosh": math.cosh,
    "exp": math.exp,
    "floor": math.floor,
    "log": math.log,
    "log10": math.log10,
    "sin": math.sin,
    "sinh": math.sinh,
    "sqrt": math.sqrt,
    "tan": math.tan,
    "tanh": math.tanh,
}
_FUNCTION_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
}
_FUNCTION_UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def compile_plot_expression(expression, variables=("x",)):
    """Compile a bounded arithmetic expression without evaluating Python code."""
    if not isinstance(expression, str) or not expression.strip() or len(expression) > 300:
        raise ValueError("Chaque fonction doit être une expression de 1 à 300 caractères.")
    source = expression.strip().replace("^", "**")
    try:
        tree = ast.parse(source, mode="eval")
    except (SyntaxError, ValueError) as error:
        raise ValueError(f"Expression de fonction invalide : {expression[:80]}") from error
    if sum(1 for _ in ast.walk(tree)) > 100:
        raise ValueError("L'expression de fonction est trop complexe.")

    def evaluate(node, values):
        if isinstance(node, ast.Expression):
            return evaluate(node.body, values)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        if isinstance(node, ast.Name):
            if node.id == "pi":
                return math.pi
            if node.id == "e":
                return math.e
            if node.id not in variables:
                raise ValueError(f"Variable non autorisée dans la fonction : {node.id}")
            return values[node.id]
        if isinstance(node, ast.UnaryOp) and type(node.op) in _FUNCTION_UNARY_OPERATORS:
            return _FUNCTION_UNARY_OPERATORS[type(node.op)](evaluate(node.operand, values))
        if isinstance(node, ast.BinOp) and type(node.op) in _FUNCTION_BINARY_OPERATORS:
            left = evaluate(node.left, values)
            right = evaluate(node.right, values)
            if isinstance(node.op, ast.Pow) and abs(right) > 12:
                raise ValueError("Les exposants sont limités à 12.")
            return _FUNCTION_BINARY_OPERATORS[type(node.op)](left, right)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            function = _FUNCTIONS.get(node.func.id)
            if function is None or node.keywords or not 1 <= len(node.args) <= 2:
                raise ValueError("Fonction ou arguments non autorisés dans l'expression.")
            return function(*(evaluate(argument, values) for argument in node.args))
        raise ValueError("Syntaxe non autorisée dans l'expression de fonction.")

    def compiled(**values):
        try:
            result = float(evaluate(tree, values))
        except (ArithmeticError, OverflowError, TypeError) as error:
            raise ValueError("La fonction produit une valeur non définie.") from error
        if not math.isfinite(result):
            raise ValueError("La fonction produit une valeur non finie.")
        return result

    return compiled


def _validate_plot_range(value, name):
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError(f"{name} doit contenir exactement deux nombres.")
    minimum, maximum = (parse_chart_number(item) for item in value)
    if maximum <= minimum:
        raise ValueError(f"La borne maximale de {name} doit dépasser la borne minimale.")
    if maximum - minimum > 1e9:
        raise ValueError(f"L'étendue de {name} ne peut pas dépasser 1 000 000 000.")
    return [minimum, maximum]


def plot_function(title, functions, x_range, y_range):
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Le titre du graphique est obligatoire.")
    if not isinstance(functions, list) or not 1 <= len(functions) <= 8:
        raise ValueError("Fournis de 1 à 8 fonctions.")
    validated_x = _validate_plot_range(x_range, "x_range")
    validated_y = _validate_plot_range(y_range, "y_range")
    parsed = []
    for index, item in enumerate(functions):
        if not isinstance(item, dict):
            raise ValueError("Chaque fonction doit contenir un nom et une expression.")
        name = item.get("name", f"f{index + 1}")
        expression = item.get("expression")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Le nom de chaque fonction est obligatoire.")
        compiled = compile_plot_expression(expression, ("x",))
        samples = (
            validated_x[0] + (validated_x[1] - validated_x[0]) * index / 128
            for index in range(129)
        )
        if not any(
            _plot_value_is_defined(compiled, x=value)
            for value in samples
        ):
            raise ValueError(f"La fonction {name.strip()} n'est définie nulle part sur x_range.")
        parsed.append({
            "name": name.strip()[:40],
            "expression": expression.strip(),
        })
    return {
        "plot": {
            "plot_type": "function",
            "title": title.strip()[:120],
            "functions": parsed,
            "x_range": validated_x,
            "y_range": validated_y,
        }
    }


def plot_surface(title, expression, x_range, y_range, z_range, resolution=None):
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Le titre du graphique 3D est obligatoire.")
    if resolution is None:
        resolution = SURFACE_RESOLUTION_DEFAULT
    if (
        isinstance(resolution, bool)
        or not isinstance(resolution, int)
        or not 51 <= resolution <= 301
    ):
        raise ValueError("La résolution doit être un entier entre 51 et 301.")
    x_bounds = _validate_plot_range(x_range, "x_range")
    y_bounds = _validate_plot_range(y_range, "y_range")
    z_bounds = _validate_plot_range(z_range, "z_range")
    function = compile_plot_expression(expression, ("x", "y"))
    sample_count = resolution
    defined = []
    for row in range(sample_count):
        y_value = y_bounds[0] + (y_bounds[1] - y_bounds[0]) * row / (sample_count - 1)
        defined_row = []
        for column in range(sample_count):
            x_value = x_bounds[0] + (x_bounds[1] - x_bounds[0]) * column / (sample_count - 1)
            defined_row.append(_plot_value_is_defined(function, x=x_value, y=y_value))
        defined.append(defined_row)
    if not any(
        all(defined[row + row_offset][column + column_offset]
            for row_offset, column_offset in ((0, 0), (0, 1), (1, 0), (1, 1)))
        for row in range(sample_count - 1)
        for column in range(sample_count - 1)
    ):
        raise ValueError("La fonction ne produit aucune portion de surface définie sur cette plage.")
    return {
        "surface": {
            "plot_type": "surface3d",
            "title": title.strip()[:120],
            "expression": expression.strip(),
            "x_range": x_bounds,
            "y_range": y_bounds,
            "z_range": z_bounds,
            "resolution": resolution,
        }
    }


def _plot_value_is_defined(function, **values):
    try:
        function(**values)
        return True
    except (ValueError, ArithmeticError, OverflowError):
        return False


_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
_UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def parse_chart_number(value):
    """Parse a finite number or a small arithmetic expression without eval."""
    if isinstance(value, bool):
        raise ValueError("Les valeurs doivent être des nombres, pas des booléens.")
    if isinstance(value, (int, float)):
        try:
            result = float(value)
        except OverflowError as error:
            raise ValueError("Les valeurs numériques doivent être finies.") from error
        if math.isfinite(result):
            return result
        raise ValueError("Les valeurs numériques doivent être finies.")
    if not isinstance(value, str) or not value.strip() or len(value) > 80:
        raise ValueError("Expression numérique invalide (80 caractères maximum).")

    expression = re.sub(
        r"(?<![A-Za-z])(?:sqrt|√|V)\s*(\([^()]*\)|(?:\d+(?:\.\d*)?|\.\d+))",
        r"sqrt(\1)",
        value.strip(),
    )
    try:
        tree = ast.parse(expression, mode="eval")
    except (SyntaxError, ValueError) as error:
        raise ValueError("Expression numérique invalide.") from error

    nodes = list(ast.walk(tree))
    if len(nodes) > 32:
        raise ValueError("Expression numérique trop complexe.")

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPERATORS:
            return _BINARY_OPERATORS[type(node.op)](evaluate(node.left), evaluate(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPERATORS:
            return _UNARY_OPERATORS[type(node.op)](evaluate(node.operand))
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "sqrt"
            and len(node.args) == 1
            and not node.keywords
        ):
            return math.sqrt(evaluate(node.args[0]))
        raise ValueError("Seuls les nombres, +, -, *, / et √ (ou sqrt) sont acceptés.")

    try:
        result = float(evaluate(tree))
    except (ArithmeticError, OverflowError) as error:
        raise ValueError("Expression numérique invalide ou non finie.") from error
    if not math.isfinite(result):
        raise ValueError("Expression numérique invalide ou non finie.")
    return result


def plot_chart(
    title, x_values, y_values=None, chart_type="line", x_label="", y_label="",
    series=None,
):
    if series is None:
        if y_values is None:
            raise ValueError("Fournis y_values ou une liste de séries.")
        series = [{"name": "Série 1", "y_values": y_values}]
    elif y_values is not None:
        raise ValueError("Utilise y_values ou series, pas les deux.")
    if not isinstance(series, list) or not 1 <= len(series) <= 8:
        raise ValueError("Fournis de 1 à 8 séries.")
    if (
        not isinstance(x_values, list)
        or not x_values
        or len(x_values) > 100
    ):
        raise ValueError("Fournis de 1 à 100 valeurs X.")
    if chart_type not in {"line", "bar"}:
        raise ValueError("chart_type doit être line ou bar.")

    if any(isinstance(value, bool) or not isinstance(value, (str, int, float)) for value in x_values):
        raise ValueError("Les valeurs X doivent être numériques, des expressions mathématiques ou des libellés texte.")

    parsed_x = []
    for value in x_values:
        try:
            parsed_x.append(parse_chart_number(value))
        except ValueError:
            parsed_x.append(None)

    if all(value is not None for value in parsed_x):
        x_is_numeric = True
        validated_x = parsed_x
    elif all(isinstance(value, str) for value in x_values):
        x_is_numeric = False
        validated_x = [value[:40] for value in x_values]
    else:
        raise ValueError("Les valeurs X doivent être soit toutes numériques, soit toutes des libellés texte.")
    x_display_labels = [
        value[:40] if isinstance(value, str) else f"{parsed:g}"
        for value, parsed in zip(x_values, parsed_x)
    ]

    parsed_series = []
    for index, item in enumerate(series):
        if not isinstance(item, dict):
            raise ValueError("Chaque série doit contenir un nom et une liste y_values.")
        name = item.get("name", f"Série {index + 1}")
        values = item.get("y_values")
        if (
            not isinstance(name, str)
            or not isinstance(values, list)
            or len(values) != len(x_values)
        ):
            raise ValueError("Chaque série doit avoir un nom et autant de valeurs Y que de valeurs X.")
        vals = [parse_chart_number(value) for value in values]
        display_labels = [
            value[:40] if isinstance(value, str) else f"{numeric:g}"
            for value, numeric in zip(values, vals)
        ]
        parsed_series.append({
            "name": name.strip()[:40] or f"Série {index + 1}",
            "y_values": vals,
            "y_display_labels": display_labels,
        })

    first_series = parsed_series[0]

    return {
        "chart": {
            "title": str(title)[:120],
            "x_values": validated_x,
            "x_display_labels": x_display_labels,
            "x_axis_type": "numeric" if x_is_numeric else "category",
            "y_values": first_series["y_values"],
            "y_display_labels": first_series["y_display_labels"],
            "series": parsed_series,
            "chart_type": chart_type,
            "x_label": str(x_label)[:80],
            "y_label": str(y_label)[:80],
        }
    }
