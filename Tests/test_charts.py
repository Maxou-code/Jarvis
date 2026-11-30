import unittest
from unittest.mock import patch

from Tools.charts import compile_plot_expression, plot_function, plot_surface
from Tools.schemas import tools


class FunctionPlotTests(unittest.TestCase):
    def test_function_plot_accepts_multiple_functions_and_power_notation(self):
        result = plot_function(
            "Fonctions",
            [
                {"name": "parabole", "expression": "x^2"},
                {"name": "sinus", "expression": "sin(x)"},
            ],
            [-2, 2],
            [-1, 4],
        )["plot"]
        self.assertEqual(result["plot_type"], "function")
        self.assertEqual(len(result["functions"]), 2)
        self.assertEqual(result["x_range"], [-2.0, 2.0])

    def test_function_plot_tool_is_registered_with_dispatch_name(self):
        function_tool = next(
            tool["function"]
            for tool in tools
            if tool["function"]["name"] == "plot_function"
        )
        self.assertIn("functions", function_tool["parameters"]["properties"])
        self.assertIn("PNG 16:9", function_tool["description"])

    def test_function_expressions_reject_python_access(self):
        with self.assertRaises(ValueError):
            compile_plot_expression("__import__('os').system('whoami')")(x=0)

    def test_function_ranges_and_series_count_are_validated(self):
        with self.assertRaisesRegex(ValueError, "x_range"):
            plot_function("test", [{"name": "f", "expression": "x"}], [2, 2], [-1, 1])
        with self.assertRaisesRegex(ValueError, "1 à 8"):
            plot_function(
                "test",
                [{"name": str(index), "expression": "x"} for index in range(9)],
                [-1, 1],
                [-1, 1],
            )

    def test_function_may_be_undefined_at_part_of_its_range(self):
        result = plot_function(
            "racine",
            [{"name": "racine", "expression": "sqrt(x)"}],
            [-2, 2],
            [0, 2],
        )
        self.assertEqual(result["plot"]["functions"][0]["expression"], "sqrt(x)")


class SurfacePlotTests(unittest.TestCase):
    def test_surface_has_bounded_grid_and_three_axis_ranges(self):
        result = plot_surface(
            "Surface",
            "x^2 + y^2",
            [-1, 1],
            [-2, 2],
            [0, 5],
        )["surface"]
        self.assertEqual(result["plot_type"], "surface3d")
        self.assertEqual(result["x_range"], [-1.0, 1.0])
        self.assertEqual(result["expression"], "x^2 + y^2")
        self.assertEqual(result["resolution"], 151)
        self.assertNotIn("z_values", result)

    def test_surface_resolution_is_bounded_and_configurable(self):
        result = plot_surface(
            "Surface",
            "x^2 + y^2",
            [-1, 1],
            [-1, 1],
            [-1, 2],
            resolution=251,
        )["surface"]
        self.assertEqual(result["resolution"], 251)
        for invalid_resolution in (True, 50, 302, 151.5):
            with self.subTest(resolution=invalid_resolution):
                with self.assertRaises(ValueError):
                    plot_surface(
                        "Surface",
                        "x",
                        [-1, 1],
                        [-1, 1],
                        [-1, 1],
                        resolution=invalid_resolution,
                    )

    def test_surface_uses_configured_default_resolution(self):
        with patch("Tools.charts.SURFACE_RESOLUTION_DEFAULT", 201):
            result = plot_surface(
                "Surface",
                "x",
                [-1, 1],
                [-1, 1],
                [-1, 1],
            )["surface"]
        self.assertEqual(result["resolution"], 201)

    def test_surface_supports_undefined_regions(self):
        result = plot_surface("Log", "log(x)", [-1, 2], [-1, 1], [-5, 1])["surface"]
        self.assertEqual(result["expression"], "log(x)")

    def test_surface_result_stays_compact_for_ollama(self):
        import json

        result = plot_surface(
            "Surface",
            "sin(sqrt(x^2+y^2))",
            [-10, 10],
            [-10, 10],
            [-1, 1],
        )["surface"]
        self.assertLess(len(json.dumps(result)), 300)

    def test_new_plot_tools_are_advertised(self):
        names = {tool["function"]["name"] for tool in tools}
        self.assertIn("plot_function", names)
        self.assertIn("plot_surface", names)


if __name__ == "__main__":
    unittest.main()
