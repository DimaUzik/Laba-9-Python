"""Тести Flask-додатку (використовується тимчасова база даних)."""
import os
import tempfile
import unittest

from src.project_manager.app import create_app


class TestApp(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.app = create_app(os.path.join(self.dir.name, "test.db"))
        self.client = self.app.test_client()

    def page(self):
        return self.client.get("/").get_data(as_text=True)

    def add_project(self, name="Сайт"):
        self.client.post("/add_project", data={"name": name})

    def test_index_empty(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Проєктів ще немає", self.page())

    def test_add_project(self):
        self.add_project("Мобільний додаток")
        self.assertIn("Мобільний додаток", self.page())

    def test_empty_project_name_ignored(self):
        self.add_project("   ")
        self.assertIn("Проєктів ще немає", self.page())

    def test_add_task(self):
        self.add_project()
        self.client.post("/add", data={"project_id": 1, "content": "Зробити макет", "deadline": "2026-01-10"})
        html = self.page()
        self.assertIn("Зробити макет", html)
        self.assertIn("2026-01-10", html)
        self.assertIn("не виконано", html)

    def test_add_task_to_missing_project(self):
        self.client.post("/add", data={"project_id": 99, "content": "Нічого"})
        self.assertNotIn("Нічого", self.page())

    def test_mark_done_and_back(self):
        self.add_project()
        self.client.post("/add", data={"project_id": 1, "content": "Тест"})
        self.client.post("/done/1")
        self.assertIn("Завдань виконано: 1 з 1", self.page())
        self.client.post("/done/1")
        self.assertIn("Завдань виконано: 0 з 1", self.page())

    def test_delete_task(self):
        self.add_project()
        self.client.post("/add", data={"project_id": 1, "content": "Видалити мене"})
        self.client.post("/delete/1")
        self.assertNotIn("Видалити мене", self.page())

    def test_delete_project_removes_tasks(self):
        self.add_project()
        self.client.post("/add", data={"project_id": 1, "content": "Завдання проєкту"})
        self.client.post("/delete_project/1")
        html = self.page()
        self.assertNotIn("Завдання проєкту", html)
        self.assertIn("Проєктів ще немає", html)

    def test_get_not_allowed_for_changes(self):
        self.assertEqual(self.client.get("/delete/1").status_code, 405)


if __name__ == "__main__":
    unittest.main()
