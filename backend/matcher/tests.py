import pymupdf
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase

from matcher.utils.parser import extract_required_experience
from matcher.utils.skills import extract_skills


def pdf(text):
    doc = pymupdf.open()
    doc.new_page().insert_text((72, 72), text)
    return SimpleUploadedFile("cv.pdf", doc.tobytes(), content_type="application/pdf")


class SkillTests(SimpleTestCase):
    def test_symbol_skills(self):
        self.assertEqual(extract_skills("C++, C#"), ["c#", "c++"])

    def test_no_false_positives(self):
        self.assertEqual(extract_skills("R&D team, ready to go"), [])

    def test_aliases_and_short_names(self):
        self.assertEqual(extract_skills("Node.js, Go, R"), ["go", "nodejs", "r"])


class ExperienceTests(SimpleTestCase):
    def test_range_uses_lower_bound(self):
        self.assertEqual(extract_required_experience("3-5 years"), 3)

    def test_decimal(self):
        self.assertEqual(extract_required_experience("1.5 years"), 1.5)


class ApiTests(SimpleTestCase):
    def setUp(self):
        cache.clear()

    def post(self, resume, jd="Python and Django developer"):
        return self.client.post("/api/match/", {"resume": resume, "job_description": jd})

    def test_match(self):
        response = self.post(pdf("Python Django"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["matched_skills"], ["django", "python"])

    def test_rejects_non_pdf(self):
        response = self.post(SimpleUploadedFile("cv.pdf", b"hello"))
        self.assertEqual(response.status_code, 400)

    def test_requires_job_description(self):
        self.assertEqual(self.post(pdf("Python"), "").status_code, 400)
