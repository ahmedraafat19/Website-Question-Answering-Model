from pathlib import Path
import unittest

from website_qa import WebsiteQASystem


ROOT = Path(__file__).resolve().parents[1]


class WebsiteQATests(unittest.TestCase):
    def test_answers_from_sample_html(self):
        qa = WebsiteQASystem()
        qa.ingest_file(str(ROOT / "data" / "sample_site.html"))

        answer = qa.ask("ماذا يقدم قسم الفتاوى في إسلام ويب؟")

        self.assertIn("فتاوى شرعية", answer.answer)
        self.assertGreater(answer.confidence, 0)
        self.assertTrue(answer.sources)

    def test_unknown_question_returns_no_answer(self):
        qa = WebsiteQASystem()

        answer = qa.ask("ما سعر الاشتراك؟")

        self.assertEqual(answer.confidence, 0.0)
        self.assertIn("could not find", answer.answer)

    def test_list_question_returns_items_not_heading(self):
        qa = WebsiteQASystem()
        qa.ingest_html(
            """
            <html>
              <body>
                <h1>Faculty of Computer Science and Information Technology</h1>
                <h2>Departments</h2>
                <ul>
                  <li>Computer Science Program (CSC)</li>
                  <li>Artificial Intelligence And Data Science Program (AID)</li>
                  <li>Computer Networks And Cyber Security Program (CNC)</li>
                  <li>BioInformatics Program (BIF)</li>
                </ul>
              </body>
            </html>
            """,
            "ejust-sample",
        )

        answer = qa.ask(
            "What are the departments in Faculty of Computer Science and Information Technology?"
        )

        self.assertIn("Computer Science Program (CSC)", answer.answer)
        self.assertIn("Computer Networks And Cyber Security Program (CNC)", answer.answer)
        self.assertNotEqual(answer.answer.strip(), "Departments")


if __name__ == "__main__":
    unittest.main()
