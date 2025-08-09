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
        """Test job seeker profile creation with enhanced fields"""
        profile_data = {
            "first_name": "Sophie",
            "last_name": "Martineau",
            "phone": "(514) 555-0123",
            "neighborhoods": ["Le Plateau-Mont-Royal", "Ville-Marie (Centre-Ville)"],
            "soft_skills": ["reliable", "punctual", "motivated", "team_player"],
            "motivation_text": "Je suis une personne dynamique et passionnée par le service à la clientèle. J'ai toujours aimé travailler dans des environnements où je peux interagir avec les gens et créer des expériences positives. Je suis très motivée à apprendre de nouvelles compétences et à contribuer au succès de l'équipe.",
            "availability_days": ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"],
            "availability_hours": "flexible",
            "work_time_preference": "temps_partiel",
            "start_date_availability": "immédiatement",
            "experiences": [
                {
                    "company": "Café Central",
                    "position": "Serveuse",
                    "duration": "6 mois",
                    "description": "Service à la clientèle, prise de commandes, caisse"
                },
                {
                    "company": "Boutique Mode Plus",
                    "position": "Vendeuse",
                    "duration": "1 an",
                    "description": "Vente au détail, conseil clientèle, gestion inventaire"
                }
            ]
        }
        
        success, response = self.run_test(
            "Create Enhanced Job Seeker Profile",
            "POST",
            "/profiles/job-seeker",
            200,
            data=profile_data
        )
        
        if success:
            print(f"   Profile: {response.get('first_name')} {response.get('last_name')}")
            print(f"   Phone: {response.get('phone')}")
            print(f"   Neighborhoods: {response.get('neighborhoods')}")
            print(f"   Soft Skills: {response.get('soft_skills')}")
            print(f"   Work Preference: {response.get('work_time_preference')}")
            print(f"   Start Date: {response.get('start_date_availability')}")
            print(f"   Experiences: {len(response.get('experiences', []))} entries")
        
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

    def test_employer_role_selection(self):
        """Test role selection for employer"""
        success, response = self.run_test(
            "Role Selection (Employer)",
            "POST",
            "/auth/select-role",
            200,
            data={"role": "employer"}
        )
        return success

    def test_enhanced_employer_profile_creation(self):
        """Test enhanced employer profile creation with all new fields"""
        profile_data = {
            "company_name": "Café Montréal Plus",
            "contact_person": "Marie Tremblay",
            "address": "1234 Rue Saint-Denis, Montréal, QC H2X 3K2",
            "phone": "(514) 987-6543",
            "description": "Café Montréal Plus est un café-bistro familial situé au cœur du Plateau Mont-Royal. Nous servons des cafés de spécialité, des pâtisseries fraîches et des repas légers dans une atmosphère chaleureuse et accueillante. Notre équipe dynamique valorise le service à la clientèle exceptionnel et l'esprit d'équipe.",
            "company_culture": "Nous valorisons la créativité, le respect mutuel et l'excellence dans le service. Notre équipe travaille dans un environnement collaboratif où chaque membre est encouragé à contribuer ses idées et à grandir professionnellement.",
            "work_environment": "Environnement de travail dynamique et énergique avec une équipe jeune et passionnée. Espace moderne avec équipement de pointe, musique d'ambiance et atmosphère décontractée mais professionnelle.",
            "benefits_offered": "Salaire compétitif, pourboires partagés, repas gratuits pendant les quarts de travail, formation continue, horaires flexibles, opportunités d'avancement, rabais employé sur tous les produits.",
            "company_size": "small",
            "industry_sector": "food_service",
            "languages_required": ["bilingual", "french"],
            "dress_code": "Uniforme fourni (tablier et t-shirt), chaussures fermées obligatoires, apparence soignée et professionnelle.",
            "training_provided": "Formation complète de 2 semaines incluant: techniques de barista, service à la clientèle, manipulation sécuritaire des aliments, utilisation des équipements, procédures d'ouverture/fermeture."
        }
        
        success, response = self.run_test(
            "Create Enhanced Employer Profile",
            "POST",
            "/profiles/employer",
            200,
            data=profile_data
        )
        
        if success:
            print(f"   Company: {response.get('company_name')}")
            print(f"   Industry: {response.get('industry_sector')}")
            print(f"   Size: {response.get('company_size')}")
            print(f"   Languages: {response.get('languages_required')}")
        
        return success

    def test_get_employer_profile(self):
        """Test getting employer profile with all enhanced fields"""
        success, response = self.run_test(
            "Get Enhanced Employer Profile",
            "GET",
            "/profiles/employer",
            200
        )
        
        if success:
            print(f"   Company: {response.get('company_name')}")
            print(f"   Description length: {len(response.get('description', ''))}")
            print(f"   Culture defined: {'Yes' if response.get('company_culture') else 'No'}")
            print(f"   Benefits defined: {'Yes' if response.get('benefits_offered') else 'No'}")
            print(f"   Training provided: {'Yes' if response.get('training_provided') else 'No'}")
        
        return success

    def test_job_creation_with_enhanced_profile(self):
        """Test job creation by employer with enhanced profile"""
        job_data = {
            "title": "Barista - Temps Partiel",
            "description": "Nous recherchons un(e) barista passionné(e) pour rejoindre notre équipe dynamique. Vous préparerez des cafés de spécialité, servirez les clients avec le sourire et maintiendrez un environnement propre et accueillant.",
            "job_type": "restaurant",
            "neighborhood": "Le Plateau-Mont-Royal",
            "salary_range": "16-18$/heure + pourboires",
            "hours_required": "20-25 heures/semaine",
            "requirements": "Expérience en service à la clientèle préférée, bilinguisme français/anglais, disponibilité fins de semaine, attitude positive et énergique."
        }
        
        success, response = self.run_test(
            "Create Job with Enhanced Profile",
            "POST",
            "/jobs",
            200,
            data=job_data
        )
        
        if success:
            self.test_job_id = response.get('id')
            print(f"   Job created: {response.get('title')}")
            print(f"   Job ID: {self.test_job_id}")
        
        return success

    def test_enhanced_job_listings(self):
        """Test job listings with enhanced company information"""
        success, response = self.run_test(
            "Get Enhanced Job Listings",
            "GET",
            "/jobs",
            200
        )
        
        if success and len(response) > 0:
            job = response[0]  # Check first job
            enhanced_fields = [
                'company_name', 'company_address', 'company_description',
                'company_culture', 'work_environment', 'benefits_offered',
                'company_size', 'industry_sector', 'languages_required',
                'dress_code', 'training_provided'
            ]
            
            print(f"   Found {len(response)} jobs")
            print(f"   First job: {job.get('title')}")
            print(f"   Company: {job.get('company_name')}")
            
            fields_present = sum(1 for field in enhanced_fields if job.get(field))
            print(f"   Enhanced fields present: {fields_present}/{len(enhanced_fields)}")
            
            # Verify key enhanced fields are present
            if job.get('company_culture') and job.get('benefits_offered') and job.get('training_provided'):
                print("   ✅ All key enhanced company fields are present")
                return True
            else:
                print("   ❌ Some enhanced company fields are missing")
                return False
        
        return success

    def test_enhanced_individual_job_details(self):
        """Test individual job details with enhanced company information"""
        if not hasattr(self, 'test_job_id') or not self.test_job_id:
            print("   ⚠️ No job ID available, skipping individual job test")
            return True
        
        success, response = self.run_test(
            "Get Enhanced Individual Job Details",
            "GET",
            f"/jobs/{self.test_job_id}",
            200
        )
        
        if success:
            enhanced_fields = [
                'company_name', 'company_address', 'company_description',
                'company_culture', 'work_environment', 'benefits_offered',
                'company_size', 'industry_sector', 'languages_required',
                'dress_code', 'training_provided'
            ]
            
            print(f"   Job: {response.get('title')}")
            print(f"   Company: {response.get('company_name')}")
            
            fields_present = sum(1 for field in enhanced_fields if response.get(field))
            print(f"   Enhanced fields present: {fields_present}/{len(enhanced_fields)}")
            
            # Verify specific enhanced fields
            if response.get('company_culture'):
                print(f"   Culture: {response.get('company_culture')[:50]}...")
            if response.get('benefits_offered'):
                print(f"   Benefits: {response.get('benefits_offered')[:50]}...")
            if response.get('training_provided'):
                print(f"   Training: {response.get('training_provided')[:50]}...")
            
            return fields_present >= 8  # At least 8 out of 11 enhanced fields should be present
        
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

    def test_enhanced_job_application_process(self):
        """Test enhanced job application process with complete candidate profile auto-population"""
        if not hasattr(self, 'test_job_id') or not self.test_job_id:
            print("   ⚠️ No job ID available, skipping application test")
            return True
        
        application_data = {
            "job_id": self.test_job_id,
            "message": "Je suis très intéressé par ce poste de barista. J'ai de l'expérience en service à la clientèle et je suis disponible immédiatement."
        }
        
        success, response = self.run_test(
            "Enhanced Job Application with Auto-Profile Population",
            "POST",
            "/applications",
            200,
            data=application_data
        )
        
        if success:
            self.test_application_id = response.get('id')
            print(f"   Application ID: {self.test_application_id}")
            print(f"   Candidate Name: {response.get('candidate_name')}")
            print(f"   Candidate Phone: {response.get('candidate_phone')}")
            print(f"   Candidate Neighborhoods: {response.get('candidate_neighborhoods')}")
            print(f"   Candidate Soft Skills: {response.get('candidate_soft_skills')}")
            print(f"   Candidate Motivation: {response.get('candidate_motivation')[:50] if response.get('candidate_motivation') else 'None'}...")
            print(f"   Candidate Availability Days: {response.get('candidate_availability_days')}")
            print(f"   Candidate Availability Hours: {response.get('candidate_availability_hours')}")
            print(f"   Employer ID: {response.get('employer_id')}")
            
            # Verify all candidate fields are populated
            required_fields = ['candidate_name', 'candidate_phone', 'candidate_neighborhoods', 
                             'candidate_soft_skills', 'candidate_motivation', 'candidate_availability_days', 
                             'candidate_availability_hours', 'employer_id']
            
            populated_fields = sum(1 for field in required_fields if response.get(field))
            print(f"   Profile fields populated: {populated_fields}/{len(required_fields)}")
            
            return populated_fields >= 6  # At least 6 out of 8 fields should be populated
        
        return success

    def test_employer_application_management_endpoints(self):
        """Test new employer application management endpoints"""
        # Test GET /api/applications/employer
        success1, response1 = self.run_test(
            "Get Employer Applications",
            "GET",
            "/applications/employer",
            200
        )
        
        if success1:
            print(f"   Found {len(response1)} applications for employer")
            if len(response1) > 0:
                app = response1[0]
                print(f"   First application: {app.get('candidate_name')} for {app.get('job_title')}")
                print(f"   Status: {app.get('status')}")
                print(f"   Applied at: {app.get('applied_at')}")
        
        # Test GET /api/applications/stats
        success2, response2 = self.run_test(
            "Get Application Statistics",
            "GET",
            "/applications/stats",
            200
        )
        
        if success2:
            print(f"   Total applications: {response2.get('total')}")
            print(f"   Pending: {response2.get('pending')}")
            print(f"   Reviewed: {response2.get('reviewed')}")
            print(f"   Contacted: {response2.get('contacted')}")
            print(f"   Accepted: {response2.get('accepted')}")
            print(f"   Rejected: {response2.get('rejected')}")
        
        # Test GET /api/data/application-statuses
        success3, response3 = self.run_test(
            "Get Application Status Options",
            "GET",
            "/data/application-statuses",
            200
        )
        
        if success3:
            print(f"   Found {len(response3)} status options")
            for status in response3:
                print(f"   Status: {status.get('value')} - {status.get('label_fr')} ({status.get('color')})")
        
        return success1 and success2 and success3

    def test_application_status_workflow(self):
        """Test complete application status workflow"""
        if not hasattr(self, 'test_application_id') or not self.test_application_id:
            print("   ⚠️ No application ID available, skipping status workflow test")
            return True
        
        # Test status updates: pending → reviewed → contacted → accepted
        status_updates = [
            ("reviewed", "Profil intéressant, expérience pertinente"),
            ("contacted", "Candidat contacté pour entrevue téléphonique"),
            ("accepted", "Candidat accepté, début lundi prochain")
        ]
        
        all_passed = True
        for status, notes in status_updates:
            update_data = {
                "status": status,
                "employer_notes": notes
            }
            
            success, response = self.run_test(
                f"Update Application Status to {status}",
                "PUT",
                f"/applications/{self.test_application_id}/status",
                200,
                data=update_data
            )
            
            if success:
                print(f"   Status updated to: {response.get('status')}")
            
            all_passed = all_passed and success
        
        return all_passed

    def test_cross_user_authorization(self):
        """Test that job seekers cannot access employer endpoints"""
        # This should be run with job seeker token
        success1, response1 = self.run_test(
            "Job Seeker Access to Employer Applications (Should Fail)",
            "GET",
            "/applications/employer",
            403
        )
        
        success2, response2 = self.run_test(
            "Job Seeker Access to Application Stats (Should Fail)",
            "GET",
            "/applications/stats",
            403
        )
        
        return success1 and success2

    def test_job_seeker_my_applications(self):
        """Test job seeker viewing their applications"""
        success, response = self.run_test(
            "Get My Applications (Job Seeker)",
            "GET",
            "/applications/my-applications",
            200
        )
        
        if success:
            print(f"   Found {len(response)} applications")
            if len(response) > 0:
                app = response[0]
                print(f"   Application: {app.get('job_title')} at {app.get('company_name')}")
                print(f"   Status: {app.get('status')}")
        
        return success

    def test_invalid_endpoints(self):
        """Test some invalid endpoints to ensure proper error handling"""
        tests = [
            ("/jobs/invalid-id", "GET", 404, "Invalid Job ID"),
            ("/applications/invalid-id/status", "PUT", 404, "Invalid Application ID Status Update"),
            ("/profiles/job-seeker", "POST", 400, "Duplicate Profile Creation")  # Should fail since profile exists
        ]
        
        all_passed = True
        for endpoint, method, expected_status, name in tests:
            data = {"status": "reviewed"} if "status" in endpoint else None
            success, response = self.run_test(
                name,
                method,
                endpoint,
                expected_status,
                data=data
            )
            all_passed = all_passed and success
        
        return all_passed

def main():
    from datetime import datetime
    print("🚀 Starting Job Cité API Tests")
    print("=" * 50)
    
    tester = JobCiteAPITester()
    
    # Test sequence
    test_sequence = [
        ("Health Check", tester.test_health_check),
        ("User Registration", tester.test_user_registration),
        ("Role Selection (Job Seeker)", tester.test_role_selection),
        ("Enhanced Data Endpoints", tester.test_data_endpoints),
        ("Enhanced Job Seeker Profile Creation", tester.test_job_seeker_profile_creation),
        ("Get Job Seeker Profile", tester.test_get_job_seeker_profile),
        ("Get Jobs", tester.test_get_jobs),
        ("Get Jobs with Filters", tester.test_get_jobs_with_filters)
    ]
    
    # Create a separate employer user for employer tests
    print(f"\n🏢 Creating separate employer user for enhanced profile testing...")
    employer_tester = JobCiteAPITester()
    employer_tester.test_email = f"employer_{datetime.now().strftime('%H%M%S')}@test.com"
    
    employer_test_sequence = [
        ("Employer Registration", employer_tester.test_user_registration),
        ("Employer Role Selection", employer_tester.test_employer_role_selection),
        ("Enhanced Employer Profile Creation", employer_tester.test_enhanced_employer_profile_creation),
        ("Get Enhanced Employer Profile", employer_tester.test_get_employer_profile),
        ("Job Creation with Enhanced Profile", employer_tester.test_job_creation_with_enhanced_profile),
        ("Enhanced Job Listings", employer_tester.test_enhanced_job_listings),
        ("Enhanced Individual Job Details", employer_tester.test_enhanced_individual_job_details),
        ("Employer Application Management", employer_tester.test_employer_application_management_endpoints)
    ]
    
    # Application workflow tests (requires both job seeker and employer)
    application_workflow_tests = [
        ("Enhanced Job Application Process", tester.test_enhanced_job_application_process),
        ("Job Seeker My Applications", tester.test_job_seeker_my_applications),
        ("Cross User Authorization", tester.test_cross_user_authorization),
        ("Application Status Workflow", employer_tester.test_application_status_workflow)
    ]
    
    # Run job seeker tests
    for test_name, test_func in test_sequence:
        print(f"\n📋 Running {test_name} tests...")
        try:
            success = test_func()
            if not success:
                print(f"⚠️  {test_name} had failures")
        except Exception as e:
            print(f"💥 {test_name} crashed: {str(e)}")
    
    # Run employer tests
    for test_name, test_func in employer_test_sequence:
        print(f"\n🏢 Running {test_name} tests...")
        try:
            success = test_func()
            if not success:
                print(f"⚠️  {test_name} had failures")
        except Exception as e:
            print(f"💥 {test_name} crashed: {str(e)}")
    
    # Share job ID between testers for application workflow
    if hasattr(employer_tester, 'test_job_id'):
        tester.test_job_id = employer_tester.test_job_id
    
    # Run application workflow tests
    print(f"\n🔄 Running Application Workflow tests...")
    for test_name, test_func in application_workflow_tests:
        print(f"\n🔄 Running {test_name} tests...")
        try:
            success = test_func()
            if not success:
                print(f"⚠️  {test_name} had failures")
        except Exception as e:
            print(f"💥 {test_name} crashed: {str(e)}")
    
    # Share application ID for employer status workflow tests
    if hasattr(tester, 'test_application_id'):
        employer_tester.test_application_id = tester.test_application_id
        
        # Now test the status workflow with the shared application ID
        print(f"\n🔄 Running Application Status Workflow with shared application ID...")
        try:
            success = employer_tester.test_application_status_workflow()
            if not success:
                print(f"⚠️  Application Status Workflow had failures")
        except Exception as e:
            print(f"💥 Application Status Workflow crashed: {str(e)}")
    
    # Test employer viewing applications after job seeker applied
    print(f"\n🔄 Running Employer Applications After Job Seeker Applied...")
    try:
        success, response = employer_tester.run_test(
            "Get Employer Applications After Application",
            "GET",
            "/applications/employer",
            200
        )
        if success and len(response) > 0:
            app = response[0]
            print(f"   ✅ Found application: {app.get('candidate_name')} for {app.get('job_title')}")
            print(f"   Status: {app.get('status')}")
            print(f"   Candidate Details Present: {bool(app.get('candidate_phone') and app.get('candidate_soft_skills'))}")
        elif success:
            print(f"   ⚠️ No applications found for employer")
    except Exception as e:
        print(f"💥 Employer Applications After Application crashed: {str(e)}")
    
    # Combine test results
    total_tests = tester.tests_run + employer_tester.tests_run
    total_passed = tester.tests_passed + employer_tester.tests_passed
    
    # Print final results
    print("\n" + "=" * 50)
    print(f"📊 Final Results: {total_passed}/{total_tests} tests passed")
    print(f"   Job Seeker Tests: {tester.tests_passed}/{tester.tests_run}")
    print(f"   Employer Tests: {employer_tester.tests_passed}/{employer_tester.tests_run}")
    
    if total_passed == total_tests:
        print("🎉 All tests passed! Enhanced backend API is working correctly.")
        return 0
    else:
        print(f"⚠️  {total_tests - total_passed} tests failed.")
        return 1

if __name__ == "__main__":
    sys.exit(main())