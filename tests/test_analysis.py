"""Chunking and checking, with fake models and no API calls."""

import re
import unittest
from pathlib import Path

from langchain_core.runnables import RunnableLambda

from checker.analyzer import ChunkReport, ViolationDraft, analyze
from checker.chunker import count_words, is_heading, make_chunks
from checker.extractor import Block, extract_blocks
from checker.rules import Rule, make_rules

SAMPLE = Path(__file__).resolve().parent.parent / "samples" / "radar_station.docx"
RULE = Rule("R1", "No numbers")


def make_blocks(*texts):
    return [
        Block(f"B{number}", text, f"Section, paragraph {number}")
        for number, text in enumerate(texts, start=1)
    ]


def report(*violations):
    return ChunkReport(
        violations=[
            ViolationDraft(rule_id=r, block_id=b, quote=q, explanation="Because.")
            for r, b, q in violations
        ],
        undecidable_rule_ids=[],
    )


class Chunking(unittest.TestCase):
    def test_every_block_is_in_exactly_one_chunk(self):
        blocks = extract_blocks(SAMPLE)
        for max_words in (1, 50, 300, 5000):
            with self.subTest(max_words=max_words):
                chunks = make_chunks(blocks, max_words=max_words)
                self.assertEqual([b for c in chunks for b in c.blocks], blocks)
                for chunk in chunks:
                    size = sum(map(count_words, chunk.blocks))
                    texts = [b for b in chunk.blocks if not is_heading(b)]
                    self.assertTrue(size <= max_words or len(texts) == 1)
                    self.assertFalse(is_heading(chunk.blocks[-1]))

    def test_neighbours_are_attached_as_context(self):
        blocks = make_blocks("a a", "b b", "c c")
        middle = make_chunks(blocks, max_words=2, context_blocks=1)[1]
        self.assertEqual(middle.before, [blocks[0]])
        self.assertEqual(middle.blocks, [blocks[1]])
        self.assertEqual(middle.after, [blocks[2]])

    def test_heading_moves_to_the_chunk_of_its_text(self):
        blocks = make_blocks("one two", "Title", "three four")
        blocks[1].location = "Heading: Title"
        chunks = make_chunks(blocks, max_words=3)
        self.assertEqual([len(c.blocks) for c in chunks], [1, 2])


class Rules(unittest.TestCase):
    def test_rules_keep_their_wording_and_are_not_merged(self):
        rules = make_rules(["No speed", "  ", " No speed values "])
        self.assertEqual(rules, [Rule("R1", "No speed"), Rule("R2", "No speed values")])


class Analysis(unittest.TestCase):
    def test_all_rules_are_sent_together_once_per_chunk(self):
        prompts = []

        def model(messages):
            prompts.append(messages[1].text)
            return report()

        second = Rule("R2", "No names")
        blocks = make_blocks("a a", "b b", "c c")
        analyze(blocks, [RULE, second], RunnableLambda(model), max_words=2)
        self.assertEqual(len(prompts), 3)
        for prompt in prompts:
            self.assertIn("[R1]", prompt)
            self.assertIn("[R2]", prompt)

    def test_quotes_are_verified_and_bad_reports_are_counted(self):
        answer = report(
            ("R1", "B1", "range is  50 KM"),
            ("R1", "B1", "range is 50 km"),  # Duplicate.
            ("R1", "B1", "range is 70 km"),  # Not in the text.
            ("R7", "B1", "50 km"),  # Unknown rule.
        )
        result = analyze(
            make_blocks("The range is 50 km."), [RULE], RunnableLambda(lambda _: answer)
        )
        self.assertEqual([v.quote_verified for v in result.violations], [True, False])
        self.assertEqual(result.invalid_reports, 1)

    def test_violation_in_context_is_reported_only_once(self):
        def model(messages):
            ids = re.findall(r"^\[(B\d+)\].*50 km", messages[1].text, re.MULTILINE)
            return report(*(("R1", block_id, "50 km") for block_id in ids))

        blocks = make_blocks("a a", "50 km", "c c")
        result = analyze(blocks, [RULE], RunnableLambda(model), max_words=2)
        self.assertEqual([v.block.id for v in result.violations], ["B2"])

    def test_failed_chunk_is_reported_and_others_continue(self):
        def model(messages):
            checked = messages[1].text.split("BLOCKS TO CHECK:\n")[1]
            if checked.startswith("[B1]"):
                raise TimeoutError
            return report(("R1", "B2", "50 km"))

        result = analyze(
            make_blocks("a a", "50 km"), [RULE], RunnableLambda(model), max_words=2
        )
        self.assertEqual(len(result.violations), 1)
        self.assertEqual(result.failed_parts, ["Section, paragraph 1 (TimeoutError)"])

    def test_passage_that_violates_two_rules_is_reported_for_each(self):
        answer = report(("R1", "B1", "50 km"), ("R2", "B1", "50 km"))
        rules = [RULE, Rule("R2", "No distances")]
        result = analyze(make_blocks("50 km"), rules, RunnableLambda(lambda _: answer))
        self.assertEqual([v.rule.id for v in result.violations], ["R1", "R2"])

    def test_undecidable_rule_is_listed_once_as_unchecked(self):
        answer = ChunkReport(violations=[], undecidable_rule_ids=["R1"])
        model = RunnableLambda(lambda _: answer)
        result = analyze(make_blocks("a a", "b b"), [RULE], model, max_words=2)
        self.assertEqual(result.unchecked_rules, [RULE])


if __name__ == "__main__":
    unittest.main()
