import unittest
from run import app

class TestCourses(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_courses_list_route(self):
        # Bina login ke yeh route 302 (redirect) dega, jo ke sahi hai
        response = self.app.get('/courses')
        self.assertIn(response.status_code, [200, 302])

if __name__ == '__main__':
    unittest.main()
    