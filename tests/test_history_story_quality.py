import ast
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DAILY_SOURCE = (ROOT / "scripts" / "daily_story.py").read_text(encoding="utf-8")
CTA_SOURCE = (ROOT / "scripts" / "append_cta.py").read_text(encoding="utf-8")

TARGETS = {
    "The Dome Brunelleschi Built Over Florence",
    "Angkor's Reservoirs Supported a Vast City",
    "The Stone Enclosures of Great Zimbabwe",
    "The Earthen Mounds of Cahokia",
    "The Underground Railway That Changed London",
    "The Lock System That Made the Panama Canal Possible",
    "The Discovery of Tutankhamun's Tomb",
    "The Scrolls That Survived in a Roman Villa",
    "The Palace Complex Beneath Crete's Olive Groves",
    "The Roman Aqueduct That Still Stands in Southern France",
    "The Bridge That Opened Across the Thames",
    "The First Modern Olympic Games Returned to Athens",
    "The Walls That Protected Constantinople for Centuries",
    "The Medieval Clock That Still Keeps Time",
    "The Watch That Helped Ships Find Their Longitude",
    "Magna Carta Was Cancelled Just Weeks After It Was Sealed",
    "A Moon Landing Mission Became a Fight to Get Home",
    "The Medieval Chess Pieces Buried on a Scottish Island",
    "The Teenager Who Unearthed a Giant Sea Reptile",
    "The Map That Helped Track a Cholera Outbreak",
    "The Ancient City With Drains Beneath Its Streets",
    "The Museum That Opened to the Public in 1683",
    "The Printed Scroll Dated to the Year 868",
    "The Painted Faces That Preserved Roman-Egyptian Lives",
    "London's Beer Flood Came From a Broken Brewery Vat",
    "The Stamp That Changed How the World Sent Letters",
    "The Nurse Who Used a Diagram to Challenge Military Deaths",
    "The Glass Palace That Drew Six Million Visitors",
}


def history_records():
    tree = ast.parse(DAILY_SOURCE)
    records = {}
    for node in tree.body:
        value = None
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "history_stories"
            for target in node.targets
        ):
            value = node.value
        elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            call = node.value
            if (
                isinstance(call.func, ast.Attribute)
                and isinstance(call.func.value, ast.Name)
                and call.func.value.id == "history_stories"
                and call.func.attr == "extend"
                and call.args
            ):
                value = call.args[0]
        if isinstance(value, ast.List):
            for item in value.elts:
                if isinstance(item, ast.Tuple) and len(item.elts) >= 2:
                    record = ast.literal_eval(item)
                    records[record[0]] = record[1]
    return records


class HistoryStoryQualityTests(unittest.TestCase):
    def test_next_history_experiment_stories_have_target_length_and_hooks(self):
        records = history_records()
        self.assertTrue(TARGETS.issubset(records.keys()))
        for title in TARGETS:
            script = records[title]
            words = re.findall(r"\b[\w’'-]+\b", script)
            self.assertGreaterEqual(len(words), 75, title)
            self.assertLessEqual(len(words), 105, title)
            first_sentence = re.split(r"(?<=[.!?])\s+", script.strip())[0]
            self.assertLessEqual(len(re.findall(r"\b[\w’'-]+\b", first_sentence)), 14, title)
            self.assertNotRegex(first_sentence, r"^(?:In \d{4}|In the \w+ century|On \w+ \d{1,2}, \d{4})")
            self.assertNotIn("Like and subscribe", script)

    def test_history_skips_generic_cta_but_business_cta_remains(self):
        history_branch = CTA_SOURCE.index('if CHANNEL == "history":')
        spoken_cta = CTA_SOURCE.index('spoken = "Like and subscribe.')
        self.assertLess(history_branch, spoken_cta)
        self.assertIn('print("CTA_OUTRO=SKIPPED_HISTORY")', CTA_SOURCE)


if __name__ == "__main__":
    unittest.main()
