
import unittest
import os
from app import app, db, Farmer, CropAssignment

class TestDashboard(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        # Use in-memory database for tests
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = app.test_client()

        with app.app_context():
            db.create_all()

            # Create a farmer and a crop
            f = Farmer(name_en="Test Farmer", phone="123", location_lat=0, location_lon=0, total_land_area=1)
            db.session.add(f)
            db.session.commit()

            c = CropAssignment(farmer_id=f.id, crop_name="Test Crop", decision_source="Test")
            db.session.add(c)
            db.session.commit()

    def tearDown(self):
        with app.app_context():
            db.session.remove()
            db.drop_all()

    def test_dashboard_access(self):
        response = self.client.get('/dashboard')
        self.assertEqual(response.status_code, 200)
        # Check if farmer name and crop name appear in the response
        self.assertIn(b'Test Farmer', response.data)
        self.assertIn(b'Test Crop', response.data)

if __name__ == '__main__':
    unittest.main()
