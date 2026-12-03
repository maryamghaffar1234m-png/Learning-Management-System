import unittest
from run import app

class TestTeacher(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_teacher_dashboard_route(self):
        response = self.app.get('/teacher/dashboard')
        self.assertIn(response.status_code, [200, 302])

if __name__ == '__main__':
    unittest.main()
    