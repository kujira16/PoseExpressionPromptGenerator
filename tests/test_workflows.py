"""The sample workflows must match the nodes: ComfyUI restores widget values by position."""

import glob
import importlib
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(ROOT))

try:
    pack = importlib.import_module(os.path.basename(ROOT))
except ImportError:
    raise unittest.SkipTest("torch is not installed (use ComfyUI's Python)")

WIDGET_TYPES = ("INT", "FLOAT", "STRING", "BOOLEAN")


def widgets(node_class):
    """(name, spec) of each widget, with the control ComfyUI adds after a seed."""
    inputs = node_class.INPUT_TYPES()
    for name, spec in {**inputs["required"], **inputs.get("optional", {})}.items():
        if len(spec) > 1 and spec[1].get("forceInput"):
            continue
        if isinstance(spec[0], list) or spec[0] in WIDGET_TYPES:
            yield name, spec
            if name == "seed":
                yield "control_after_generate", (["fixed", "increment", "decrement", "randomize"],)


class WorkflowTest(unittest.TestCase):
    def workflows(self):
        for path in sorted(glob.glob(os.path.join(ROOT, "example_workflows", "*.json"))):
            with open(path, encoding="utf-8") as f:
                yield os.path.basename(path), json.load(f)

    def test_widget_values_fit_the_nodes(self):
        for name, workflow in self.workflows():
            for node in workflow["nodes"]:
                node_class = pack.NODE_CLASS_MAPPINGS.get(node["type"])
                values = node.get("widgets_values") or []
                if node_class is None:
                    continue
                # Older files may stop early (new widgets are added at the end).
                for (widget, spec), value in zip(widgets(node_class), values):
                    with self.subTest(workflow=name, node=node["type"], widget=widget):
                        if isinstance(spec[0], list):
                            self.assertIn(value, spec[0])
                        elif spec[0] in ("INT", "FLOAT"):
                            self.assertIsInstance(value, (int, float))
                        elif spec[0] == "BOOLEAN":
                            self.assertIsInstance(value, bool)
                        else:
                            self.assertIsInstance(value, str)

    def test_links_join_matching_sockets(self):
        for name, workflow in self.workflows():
            nodes = {node["id"]: node for node in workflow["nodes"]}
            for link, source, output, target, slot, _ in workflow["links"]:
                with self.subTest(workflow=name, link=link):
                    out = nodes[source]["outputs"][output]
                    into = nodes[target]["inputs"][slot]
                    self.assertIn(link, out["links"])
                    self.assertEqual(into["link"], link)
                    self.assertTrue(into["type"] == "*" or into["type"] == out["type"])


class ChooseEditAreaTest(unittest.TestCase):
    def setUp(self):
        import torch
        self.node = pack.NODE_CLASS_MAPPINGS["ChooseEditArea"]()
        self.empty = torch.zeros(1, 64, 64)
        self.full = torch.ones(1, 64, 64)

    def test_painted_area_wins_without_detection(self):
        self.assertEqual(self.node.check_lazy_status(self.full, "face"), [])
        self.assertIs(self.node.choose(self.full, "face")[0], self.full)

    def test_no_area_means_whole_picture(self):
        self.assertEqual(self.node.check_lazy_status(self.empty, ""), [])
        self.assertIs(self.node.choose(self.empty, "")[0], self.empty)

    def test_detection_is_used(self):
        self.assertEqual(self.node.check_lazy_status(self.empty, "face"), ["detected"])
        self.assertIs(self.node.choose(self.empty, "face", self.full)[0], self.full)

    def test_nothing_found_explains(self):
        with self.assertRaisesRegex(ValueError, "face"):
            self.node.choose(self.empty, "face", self.empty)


if __name__ == "__main__":
    unittest.main()
