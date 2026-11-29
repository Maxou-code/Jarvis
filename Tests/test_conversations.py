import tempfile
import unittest
from pathlib import Path

from Core.conversations import ConversationStore


class ConversationSurfaceTests(unittest.TestCase):
    def test_surface_graph_is_saved_and_restored(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            store = ConversationStore(Path(temporary_directory) / "conversations.sqlite3")
            conversation = store.create()
            surface_data = {
                "plot_type": "surface3d",
                "title": "Paraboloïde",
                "expression": "x^2 + y^2",
                "x_range": [-2, 2],
                "y_range": [-2, 2],
                "z_range": [0, 8],
            }
            conversation["messages"].extend([
                {"role": "user", "content": "Trace la surface"},
                {"role": "surface3d", "data": surface_data},
            ])

            store.save(conversation)

            restored = store.get(conversation["id"])
            self.assertEqual(restored["messages"][1]["role"], "surface3d")
            self.assertEqual(restored["messages"][1]["data"], surface_data)


if __name__ == "__main__":
    unittest.main()
