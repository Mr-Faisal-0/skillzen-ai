import io
import os
import tempfile
import unittest

from app import create_app, db
from app.models import Admin


class TestAuthAndProfiles(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        db_path = os.path.join(self.tmpdir.name, 'test.db')
        self.app = create_app({
            'TESTING': True,
            'SQLALCHEMY_DATABASE_URI': f'sqlite:///{db_path}',
            'SECRET_KEY': 'test-secret-key',
            'UPLOAD_FOLDER': self.tmpdir.name,
            'ADMIN_EMAIL': 'admin@skillzen.com',
        })
        self.client = self.app.test_client()

        with self.app.app_context():
            admin = Admin(username='admin@skillzen.com', email='admin@skillzen.com')
            admin.set_password('adminskillzen@123')
            db.session.add(admin)

            legacy = Admin(username='Admin', email='other@skillzen.com')
            legacy.set_password('otherpass')
            db.session.add(legacy)
            db.session.commit()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.engine.dispose()
        self.tmpdir.cleanup()

    def test_admin_auth_lifecycle(self):
        res = self.client.get('/auth/check')
        self.assertFalse(res.get_json()['authenticated'])

        # Unauthenticated /admin redirects to /login and API is 401
        self.assertEqual(self.client.get('/admin').status_code, 302)
        self.assertEqual(self.client.get('/admin/companies').status_code, 401)

        # Non-designated admin account blocked even with matching password
        self.assertEqual(
            self.client.post('/auth/login', json={'username': 'Admin', 'password': 'otherpass'}).status_code,
            401,
        )
        self.assertEqual(
            self.client.post('/auth/unified-login', json={'identifier': 'other@skillzen.com', 'password': 'otherpass'}).status_code,
            401,
        )

        # Bad password for admin@skillzen.com
        bad = self.client.post('/auth/login', json={'username': 'admin@skillzen.com', 'password': 'wrong'})
        self.assertEqual(bad.status_code, 401)

        # Good login via /auth/login
        ok = self.client.post('/auth/login', json={'username': 'admin@skillzen.com', 'password': 'adminskillzen@123'})
        self.assertEqual(ok.status_code, 200)
        self.assertTrue(self.client.get('/auth/check').get_json()['authenticated'])
        self.assertEqual(self.client.get('/admin').status_code, 200)
        self.assertEqual(self.client.get('/admin/companies').status_code, 200)

        # Logout
        self.assertEqual(self.client.post('/auth/logout').status_code, 200)
        self.assertFalse(self.client.get('/auth/check').get_json()['authenticated'])

        # Unified login port routes admin@skillzen.com + adminskillzen@123 -> /admin
        uni_admin = self.client.post('/auth/unified-login', json={
            'identifier': 'admin@skillzen.com',
            'password': 'adminskillzen@123',
        })
        self.assertEqual(uni_admin.status_code, 200)
        self.assertEqual(uni_admin.get_json()['role'], 'admin')
        self.assertEqual(uni_admin.get_json()['redirect'], '/admin')
        self.assertTrue(self.client.get('/auth/check').get_json()['authenticated'])

        # Unified login rejects wrong password
        self.client.post('/auth/logout')
        uni_bad = self.client.post('/auth/unified-login', json={
            'identifier': 'admin@skillzen.com',
            'password': 'wrong',
        })
        self.assertEqual(uni_bad.status_code, 401)

    def test_student_registration_login_and_profile_security(self):
        # Register student
        reg = self.client.post('/auth/student/register', json={
            'full_name': 'Asha Rao',
            'email': 'asha@vtu.ac.in',
            'usn': '1BM22CS055',
            'cgpa': 8.6,
            'branch': 'CSE',
            'semester': 6,
            'college': 'BMSCE',
            'password': 'password123',
            'technical_skills': ['Python', 'React'],
            'programming_languages': ['Python', 'JavaScript'],
        })
        self.assertEqual(reg.status_code, 201)
        user_id = reg.get_json()['student']['user_id']

        # Duplicate email blocked
        dup = self.client.post('/auth/student/register', json={
            'full_name': 'Asha 2',
            'email': 'asha@vtu.ac.in',
            'password': 'password123',
        })
        self.assertEqual(dup.status_code, 409)

        # Owner can read and update profile
        prof = self.client.get(f'/profile/{user_id}')
        self.assertEqual(prof.status_code, 200)
        self.assertEqual(prof.get_json()['profile']['usn'], '1BM22CS055')

        upd = self.client.put(f'/profile/{user_id}', json={
            'github_url': 'https://github.com/asha',
            'projects': [{'name': 'ML App', 'description': 'Desc', 'technologies': ['Python']}],
        })
        self.assertEqual(upd.status_code, 200)
        self.assertGreater(upd.get_json()['profile_completeness'], 40)

        # Invalid URL rejected
        bad_url = self.client.put(f'/profile/{user_id}', json={'github_url': 'javascript:alert(1)'})
        self.assertEqual(bad_url.status_code, 400)

        # Resume upload extracts known skills from PDF bytes
        pdf_bytes = b'%PDF-1.4\n1 0 obj\n(Skills: Python, Docker, Kubernetes, PostgreSQL)\nendobj'
        res_upload = self.client.post(
            f'/profile/{user_id}/resume',
            data={'resume': (io.BytesIO(pdf_bytes), 'resume.pdf')},
            content_type='multipart/form-data',
        )
        self.assertEqual(res_upload.status_code, 200)
        detected = res_upload.get_json()['detected_skills']['technical_skills']
        self.assertIn('Docker', detected)

        # Reject bad avatar extension
        bad_avatar = self.client.post(
            f'/profile/{user_id}/avatar',
            data={'avatar': (io.BytesIO(b'notanimage'), 'shell.txt')},
            content_type='multipart/form-data',
        )
        self.assertEqual(bad_avatar.status_code, 400)

        # Logout and verify profile is now protected
        self.client.post('/auth/student/logout')
        self.assertEqual(self.client.get(f'/profile/{user_id}').status_code, 401)
        self.assertEqual(self.client.put(f'/profile/{user_id}', json={'cgpa': 9.9}).status_code, 403)

        # Login via USN
        login_usn = self.client.post('/auth/student/login', json={
            'identifier': '1bm22cs055',
            'password': 'password123',
        })
        self.assertEqual(login_usn.status_code, 200)
        self.assertTrue(self.client.get('/auth/student/me').get_json()['authenticated'])


if __name__ == '__main__':
    unittest.main()
