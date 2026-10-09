"""Unit tests for generate_toc."""

import unittest

from toc import generate_toc


class TestMarkdownToc(unittest.TestCase):
    def test_ignores_fences_and_handles_duplicates(self) -> None:
        md = "# Intro\n```bash\n# comment\n```\n## Usage\n## Usage\n"
        self.assertEqual(
            generate_toc(md),
            ["- [Intro](#intro)", "  - [Usage](#usage)", "  - [Usage](#usage-1)"],
        )


if __name__ == "__main__":
    unittest.main()
