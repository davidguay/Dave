import requests
import sys
import json
from datetime import datetime

class JobCiteAPITester:
    def __init__(self, base_url="https://6355a694-47a1-48a1-93e2-736af4b00bff.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_email = f"test_user_{datetime.now().strftime('%H%M%S')}@test.com"
        self.test_password = "TestPass123!"

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'
        
        if headers:
            test_headers.update(headers)

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if isinstance(response_data, dict) and len(response_data) < 10:
                        print(f"   Response: {response_data}")
                except:
                    pass
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Response text: {response.text[:200]}")

            return success, response.json() if response.content else {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_health_check(self):
        """Test health endpoint"""
        success, response = self.run_test(
            "Health Check",
            "GET",
            "/health",
            200
        )
        return success

    def test_user_registration(self):
        """Test user registration"""
        success, response = self.run_test(
            "User Registration",
            "POST",
            "/auth/register",
            200,
            data={"email": self.test_email, "password": self.test_password}
        )
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            self.user_id = response['user']['id']
            print(f"   Token obtained: {self.token[:20]}...")
            return True
        return False

    def test_user_login(self):
        """Test user login"""
        success, response = self.run_test(
            "User Login",
            "POST",
            "/auth/login",
            200,
            data={"email": self.test_email, "password": self.test_password}
        )
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            self.user_id = response['user']['id']
            return True
        return False

    def test_role_selection(self):
        """Test role selection"""
        success, response = self.run_test(
            "Role Selection (Job Seeker)",
            "POST",
            "/auth/select-role",
            200,
            data={"role": "job_seeker"}
        )
        return success

    def test_data_endpoints(self):
        """Test static data endpoints"""
        endpoints = [
            ("/data/neighborhoods", "Neighborhoods"),
            ("/data/job-types", "Job Types"),
            ("/data/soft-skills", "Soft Skills"),
            ("/data/company-sizes", "Company Sizes"),
            ("/data/industry-sectors", "Industry Sectors"),
            ("/data/languages", "Languages")
        ]
        
        all_passed = True
        for endpoint, name in endpoints:
            success, response = self.run_test(
                f"Get {name}",
                "GET",
                endpoint,
                200
            )
            if success:
                print(f"   Found {len(response)} {name.lower()}")
            all_passed = all_passed and success
        
        return all_passed

    def test_job_seeker_profile_creation(self):
        """Test job seeker profile creation"""
        profile_data = {
            "first_name": "Jean",
            "last_name": "Dupont",
            "phone": "(514) 123-4567",
            "neighborhoods": ["Centre-Ville", "Plateau-Mont-Royal"],
            "soft_skills": ["reliable", "punctual", "motivated"],
            "motivation_text": "Je suis très motivé à travailler et apprendre!",
            "availability_days": ["monday", "tuesday", "wednesday", "thursday", "friday"],
            "availability_hours": "flexible"
        }
        
        success, response = self.run_test(
            "Create Job Seeker Profile",
            "POST",
            "/profiles/job-seeker",
            200,
            data=profile_data
        )
        return success

    def test_get_job_seeker_profile(self):
        """Test getting job seeker profile"""
        success, response = self.run_test(
            "Get Job Seeker Profile",
            "GET",
            "/profiles/job-seeker",
            200
        )
        
        if success:
            print(f"   Profile: {response.get('first_name')} {response.get('last_name')}")
        
        return success

    def test_get_jobs(self):
        """Test getting jobs (may be empty)"""
        success, response = self.run_test(
            "Get Jobs",
            "GET",
            "/jobs",
            200
        )
        
        if success:
            print(f"   Found {len(response)} jobs")
        
        return success

    def test_get_jobs_with_filters(self):
        """Test getting jobs with filters"""
        success, response = self.run_test(
            "Get Jobs with Neighborhood Filter",
            "GET",
            "/jobs?neighborhood=Centre-Ville",
            200
        )
        
        if success:
            print(f"   Found {len(response)} jobs in Centre-Ville")
        
        return success

    def test_invalid_endpoints(self):
        """Test some invalid endpoints to ensure proper error handling"""
        tests = [
            ("/jobs/invalid-id", "GET", 404, "Invalid Job ID"),
            ("/profiles/job-seeker", "POST", 400, "Duplicate Profile Creation")  # Should fail since profile exists
        ]
        
        all_passed = True
        for endpoint, method, expected_status, name in tests:
            success, response = self.run_test(
                name,
                method,
                endpoint,
                expected_status
            )
            all_passed = all_passed and success
        
        return all_passed

def main():
    print("🚀 Starting Job Cité API Tests")
    print("=" * 50)
    
    tester = JobCiteAPITester()
    
    # Test sequence
    test_sequence = [
        ("Health Check", tester.test_health_check),
        ("User Registration", tester.test_user_registration),
        ("Role Selection", tester.test_role_selection),
        ("Data Endpoints", tester.test_data_endpoints),
        ("Job Seeker Profile Creation", tester.test_job_seeker_profile_creation),
        ("Get Job Seeker Profile", tester.test_get_job_seeker_profile),
        ("Get Jobs", tester.test_get_jobs),
        ("Get Jobs with Filters", tester.test_get_jobs_with_filters),
        ("Invalid Endpoints", tester.test_invalid_endpoints)
    ]
    
    # Run tests
    for test_name, test_func in test_sequence:
        print(f"\n📋 Running {test_name} tests...")
        try:
            success = test_func()
            if not success:
                print(f"⚠️  {test_name} had failures")
        except Exception as e:
            print(f"💥 {test_name} crashed: {str(e)}")
    
    # Print final results
    print("\n" + "=" * 50)
    print(f"📊 Final Results: {tester.tests_passed}/{tester.tests_run} tests passed")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed! Backend API is working correctly.")
        return 0
    else:
        print(f"⚠️  {tester.tests_run - tester.tests_passed} tests failed.")
        return 1

if __name__ == "__main__":
    sys.exit(main())