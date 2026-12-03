import unittest
from run import app

class TestStudent(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_student_dashboard_route(self):
        response = self.app.get('/student/dashboard')
        self.assertIn(response.status_code, [200, 302])

if __name__ == '__main__':
    unittest.main()
    
        