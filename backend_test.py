import requests
import sys
import json
from datetime import datetime

class JobCiteAPITester:
    def __init__(self, base_url="https://work-connect-7.preview.emergentagent.com/api"):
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

    # ========== PHASE 2: INTELLIGENT MATCHING ALGORITHM TESTS ==========
    
    def test_job_suggestions_for_seeker(self):
        """Test intelligent job suggestions for job seeker with compatibility scoring"""
        success, response = self.run_test(
            "Get Job Suggestions for Job Seeker",
            "GET",
            f"/matching/suggestions/jobs/{self.user_id}",
            200
        )
        
        if success:
            print(f"   Found {len(response)} job suggestions")
            if len(response) > 0:
                job = response[0]  # Check first suggestion
                print(f"   Top suggestion: {job.get('title')} at {job.get('company_name')}")
                print(f"   Compatibility score: {job.get('compatibility_score')}")
                print(f"   Match percentage: {job.get('match_percentage')}%")
                
                # Verify score breakdown exists and has all 6 criteria
                score_breakdown = job.get('score_breakdown', {})
                expected_criteria = ['geographic', 'availability', 'languages', 'soft_skills', 'experience', 'motivation']
                
                criteria_present = sum(1 for criteria in expected_criteria if criteria in score_breakdown)
                print(f"   Score breakdown criteria: {criteria_present}/{len(expected_criteria)}")
                
                # Print detailed breakdown
                for criteria in expected_criteria:
                    if criteria in score_breakdown:
                        print(f"     {criteria}: {score_breakdown[criteria]:.3f}")
                
                # Verify jobs are ranked by compatibility (highest first)
                if len(response) > 1:
                    scores = [job.get('compatibility_score', 0) for job in response]
                    is_sorted = all(scores[i] >= scores[i+1] for i in range(len(scores)-1))
                    print(f"   Jobs properly ranked by score: {'Yes' if is_sorted else 'No'}")
                    
                    return criteria_present >= 6 and is_sorted
                else:
                    return criteria_present >= 6
            else:
                print("   ⚠️ No job suggestions found")
                return True  # Not necessarily a failure if no jobs exist
        
        return success

    def test_candidate_suggestions_for_job(self):
        """Test intelligent candidate suggestions for employer with compatibility scoring"""
        if not hasattr(self, 'test_job_id') or not self.test_job_id:
            print("   ⚠️ No job ID available, skipping candidate suggestions test")
            return True
        
        success, response = self.run_test(
            "Get Candidate Suggestions for Job",
            "GET",
            f"/matching/suggestions/candidates/{self.test_job_id}",
            200
        )
        
        if success:
            print(f"   Found {len(response)} candidate suggestions")
            if len(response) > 0:
                candidate = response[0]  # Check first suggestion
                print(f"   Top candidate: {candidate.get('candidate_name')}")
                print(f"   Compatibility score: {candidate.get('compatibility_score')}")
                print(f"   Match percentage: {candidate.get('match_percentage')}%")
                print(f"   Recommendation: {candidate.get('recommendation_reason')}")
                
                # Verify score breakdown exists and has all 6 criteria
                score_breakdown = candidate.get('score_breakdown', {})
                expected_criteria = ['geographic', 'availability', 'languages', 'soft_skills', 'experience', 'motivation']
                
                criteria_present = sum(1 for criteria in expected_criteria if criteria in score_breakdown)
                print(f"   Score breakdown criteria: {criteria_present}/{len(expected_criteria)}")
                
                # Print detailed breakdown
                for criteria in expected_criteria:
                    if criteria in score_breakdown:
                        print(f"     {criteria}: {score_breakdown[criteria]:.3f}")
                
                # Verify candidates are ranked by compatibility (highest first)
                if len(response) > 1:
                    scores = [cand.get('compatibility_score', 0) for cand in response]
                    is_sorted = all(scores[i] >= scores[i+1] for i in range(len(scores)-1))
                    print(f"   Candidates properly ranked by score: {'Yes' if is_sorted else 'No'}")
                    
                    return criteria_present >= 6 and is_sorted
                else:
                    return criteria_present >= 6
            else:
                print("   ⚠️ No candidate suggestions found")
                return True  # Not necessarily a failure if no candidates exist
        
        return success

    def test_specific_compatibility_score(self):
        """Test detailed compatibility score between specific job and job seeker"""
        if not hasattr(self, 'test_job_id') or not self.test_job_id:
            print("   ⚠️ No job ID available, skipping specific compatibility test")
            return True
        
        # Get job seeker profile to get the job seeker ID
        success_profile, profile_response = self.run_test(
            "Get Job Seeker Profile for Compatibility Test",
            "GET",
            "/profiles/job-seeker",
            200
        )
        
        if not success_profile:
            print("   ⚠️ Could not get job seeker profile")
            return False
        
        job_seeker_id = profile_response.get('id')
        if not job_seeker_id:
            print("   ⚠️ No job seeker ID found in profile")
            return False
        
        success, response = self.run_test(
            "Get Specific Compatibility Score",
            "GET",
            f"/matching/score/{self.test_job_id}/{job_seeker_id}",
            200
        )
        
        if success:
            print(f"   Job: {response.get('job_title')}")
            print(f"   Candidate: {response.get('candidate_name')}")
            print(f"   Compatibility score: {response.get('compatibility_score')}")
            print(f"   Match percentage: {response.get('match_percentage')}%")
            print(f"   Recommendation: {response.get('recommendation')}")
            
            # Verify score breakdown exists and has all 6 criteria
            score_breakdown = response.get('score_breakdown', {})
            expected_criteria = ['geographic', 'availability', 'languages', 'soft_skills', 'experience', 'motivation']
            
            criteria_present = sum(1 for criteria in expected_criteria if criteria in score_breakdown)
            print(f"   Score breakdown criteria: {criteria_present}/{len(expected_criteria)}")
            
            # Print detailed breakdown with weights verification
            total_weighted_score = 0
            weights = {'geographic': 0.25, 'availability': 0.20, 'languages': 0.15, 'soft_skills': 0.20, 'experience': 0.10, 'motivation': 0.10}
            
            for criteria in expected_criteria:
                if criteria in score_breakdown:
                    score = score_breakdown[criteria]
                    weight = weights.get(criteria, 0)
                    weighted_contribution = score * weight
                    total_weighted_score += weighted_contribution
                    print(f"     {criteria}: {score:.3f} (weight: {weight:.2f}, contribution: {weighted_contribution:.3f})")
            
            print(f"   Calculated total score: {total_weighted_score:.3f}")
            print(f"   API returned score: {response.get('compatibility_score')}")
            
            # Verify the calculation is approximately correct (allowing for rounding)
            score_match = abs(total_weighted_score - response.get('compatibility_score', 0)) < 0.01
            print(f"   Score calculation accurate: {'Yes' if score_match else 'No'}")
            
            return criteria_present >= 6 and score_match
        
        return success

    def test_montreal_geographic_matching(self):
        """Test Montreal-specific geographic compatibility scoring"""
        # Create a test job seeker with specific Montreal neighborhoods
        test_neighborhoods = ["Le Plateau-Mont-Royal", "Ville-Marie (Centre-Ville)"]
        
        # Test geographic scoring by creating profiles with different neighborhood combinations
        geographic_test_data = {
            "first_name": "Marie",
            "last_name": "Géographique",
            "phone": "(514) 555-9999",
            "neighborhoods": test_neighborhoods,
            "soft_skills": ["reliable", "motivated"],
            "motivation_text": "Test geographic matching",
            "availability_days": ["monday", "tuesday", "wednesday"],
            "availability_hours": "flexible",
            "work_time_preference": "partTime",
            "experiences": []
        }
        
        # Create a temporary user for geographic testing
        geo_tester = JobCiteAPITester()
        geo_tester.test_email = f"geo_test_{datetime.now().strftime('%H%M%S')}@test.com"
        
        # Register and create profile
        if not geo_tester.test_user_registration():
            print("   ⚠️ Could not create geographic test user")
            return False
        
        if not geo_tester.test_role_selection():
            print("   ⚠️ Could not set role for geographic test user")
            return False
        
        success, response = geo_tester.run_test(
            "Create Geographic Test Profile",
            "POST",
            "/profiles/job-seeker",
            200,
            data=geographic_test_data
        )
        
        if not success:
            print("   ⚠️ Could not create geographic test profile")
            return False
        
        geo_job_seeker_id = response.get('id')
        
        # Test geographic compatibility with different job locations
        if hasattr(self, 'test_job_id') and self.test_job_id:
            success, response = geo_tester.run_test(
                "Test Geographic Compatibility",
                "GET",
                f"/matching/score/{self.test_job_id}/{geo_job_seeker_id}",
                200
            )
            
            if success:
                score_breakdown = response.get('score_breakdown', {})
                geo_score = score_breakdown.get('geographic', 0)
                
                print(f"   Geographic compatibility score: {geo_score:.3f}")
                print(f"   Job seeker neighborhoods: {test_neighborhoods}")
                
                # The score should be reasonable for Montreal area matching
                if geo_score >= 0.3:  # At least general Montreal compatibility
                    print("   ✅ Geographic scoring working correctly")
                    return True
                else:
                    print("   ❌ Geographic scoring seems too low")
                    return False
        
        print("   ⚠️ Could not test geographic compatibility - no job available")
        return True

    def test_weighted_scoring_algorithm(self):
        """Test that the weighted scoring algorithm uses correct weights"""
        if not hasattr(self, 'test_job_id') or not self.test_job_id:
            print("   ⚠️ No job ID available, skipping weighted scoring test")
            return True
        
        # Get job seeker profile
        success_profile, profile_response = self.run_test(
            "Get Profile for Weighted Scoring Test",
            "GET",
            "/profiles/job-seeker",
            200
        )
        
        if not success_profile:
            return False
        
        job_seeker_id = profile_response.get('id')
        
        success, response = self.run_test(
            "Test Weighted Scoring Algorithm",
            "GET",
            f"/matching/score/{self.test_job_id}/{job_seeker_id}",
            200
        )
        
        if success:
            score_breakdown = response.get('score_breakdown', {})
            total_score = response.get('compatibility_score', 0)
            
            # Expected weights according to requirements
            expected_weights = {
                'geographic': 0.25,      # 25%
                'availability': 0.20,    # 20%
                'languages': 0.15,       # 15%
                'soft_skills': 0.20,     # 20%
                'experience': 0.10,      # 10%
                'motivation': 0.10       # 10%
            }
            
            print("   Verifying weighted scoring algorithm:")
            calculated_total = 0
            
            for criteria, expected_weight in expected_weights.items():
                individual_score = score_breakdown.get(criteria, 0)
                weighted_contribution = individual_score * expected_weight
                calculated_total += weighted_contribution
                
                print(f"     {criteria}: {individual_score:.3f} × {expected_weight:.2f} = {weighted_contribution:.3f}")
            
            print(f"   Calculated total: {calculated_total:.3f}")
            print(f"   API returned total: {total_score:.3f}")
            print(f"   Difference: {abs(calculated_total - total_score):.3f}")
            
            # Verify weights sum to 1.0
            weights_sum = sum(expected_weights.values())
            print(f"   Weights sum to: {weights_sum:.2f} (should be 1.00)")
            
            # Test passes if calculation is accurate and weights sum correctly
            calculation_accurate = abs(calculated_total - total_score) < 0.01
            weights_correct = abs(weights_sum - 1.0) < 0.01
            
            print(f"   Calculation accurate: {'Yes' if calculation_accurate else 'No'}")
            print(f"   Weights correct: {'Yes' if weights_correct else 'No'}")
            
            return calculation_accurate and weights_correct
        
        return success

    def test_filtering_already_applied_candidates(self):
        """Test that candidate suggestions filter out already applied candidates"""
        if not hasattr(self, 'test_job_id') or not self.test_job_id:
            print("   ⚠️ No job ID available, skipping filtering test")
            return True
        
        # First, get candidate suggestions before any applications
        success1, response1 = self.run_test(
            "Get Candidates Before Application",
            "GET",
            f"/matching/suggestions/candidates/{self.test_job_id}",
            200
        )
        
        if not success1:
            return False
        
        initial_count = len(response1)
        print(f"   Candidates before application: {initial_count}")
        
        # Find our job seeker in the suggestions
        our_job_seeker_found = False
        for candidate in response1:
            if candidate.get('candidate_name') == "Sophie Martineau":  # Our test job seeker
                our_job_seeker_found = True
                break
        
        print(f"   Our job seeker in suggestions: {'Yes' if our_job_seeker_found else 'No'}")
        
        # Apply to the job (if not already applied)
        if not hasattr(self, 'test_application_id'):
            application_data = {
                "job_id": self.test_job_id,
                "message": "Test application for filtering"
            }
            
            success_app, response_app = self.run_test(
                "Apply to Job for Filtering Test",
                "POST",
                "/applications",
                200,
                data=application_data
            )
            
            if success_app:
                self.test_application_id = response_app.get('id')
                print(f"   Applied to job successfully")
            else:
                print("   ⚠️ Could not apply to job (might already be applied)")
        
        # Get candidate suggestions after application
        success2, response2 = self.run_test(
            "Get Candidates After Application",
            "GET",
            f"/matching/suggestions/candidates/{self.test_job_id}",
            200
        )
        
        if success2:
            final_count = len(response2)
            print(f"   Candidates after application: {final_count}")
            
            # Check if our job seeker is now filtered out
            our_job_seeker_still_there = False
            for candidate in response2:
                if candidate.get('candidate_name') == "Sophie Martineau":
                    our_job_seeker_still_there = True
                    break
            
            print(f"   Our job seeker still in suggestions: {'Yes' if our_job_seeker_still_there else 'No'}")
            
            # Test passes if our job seeker was initially there but is now filtered out
            if our_job_seeker_found and not our_job_seeker_still_there:
                print("   ✅ Filtering working correctly - applied candidate removed")
                return True
            elif not our_job_seeker_found:
                print("   ⚠️ Could not verify filtering - job seeker not initially found")
                return True  # Not necessarily a failure
            else:
                print("   ❌ Filtering not working - applied candidate still in suggestions")
                return False
        
        return success2

    def test_comprehensive_matching_workflow(self):
        """Test the complete intelligent matching workflow with diverse profiles"""
        print("   Testing comprehensive matching workflow...")
        
        # Create diverse job seeker profiles for testing
        diverse_profiles = [
            {
                "first_name": "Jean",
                "last_name": "Expérimenté",
                "phone": "(514) 555-1111",
                "neighborhoods": ["Rosemont-La Petite-Patrie"],
                "soft_skills": ["reliable", "punctual", "team_player", "quick_learner"],
                "motivation_text": "J'ai 5 ans d'expérience dans la restauration et je cherche un nouveau défi. Je suis passionné par le service à la clientèle et j'aime travailler en équipe.",
                "availability_days": ["monday", "tuesday", "wednesday", "thursday", "friday"],
                "availability_hours": "morning",
                "work_time_preference": "fullTime",
                "experiences": [
                    {"company": "Restaurant Le Gourmet", "position": "Serveur", "duration": "3 ans", "description": "Service à la clientèle, gestion des commandes"},
                    {"company": "Bistro Central", "position": "Barista", "duration": "2 ans", "description": "Préparation de cafés, service rapide"}
                ]
            },
            {
                "first_name": "Maria",
                "last_name": "Débutante",
                "phone": "(514) 555-2222",
                "neighborhoods": ["Côte-des-Neiges-Notre-Dame-de-Grâce"],
                "soft_skills": ["motivated", "good_attitude"],
                "motivation_text": "Je suis nouvelle sur le marché du travail et très motivée à apprendre.",
                "availability_days": ["saturday", "sunday"],
                "availability_hours": "flexible",
                "work_time_preference": "partTime",
                "experiences": []
            }
        ]
        
        created_profiles = []
        
        # Create diverse profiles
        for i, profile_data in enumerate(diverse_profiles):
            profile_tester = JobCiteAPITester()
            profile_tester.test_email = f"diverse_test_{i}_{datetime.now().strftime('%H%M%S')}@test.com"
            
            if profile_tester.test_user_registration() and profile_tester.test_role_selection():
                success, response = profile_tester.run_test(
                    f"Create Diverse Profile {i+1}",
                    "POST",
                    "/profiles/job-seeker",
                    200,
                    data=profile_data
                )
                
                if success:
                    created_profiles.append({
                        'tester': profile_tester,
                        'profile_id': response.get('id'),
                        'name': f"{profile_data['first_name']} {profile_data['last_name']}"
                    })
                    print(f"     Created profile: {profile_data['first_name']} {profile_data['last_name']}")
        
        print(f"   Created {len(created_profiles)} diverse profiles")
        
        # Test job suggestions for each profile
        if hasattr(self, 'test_job_id') and self.test_job_id:
            for profile in created_profiles:
                success, response = profile['tester'].run_test(
                    f"Job Suggestions for {profile['name']}",
                    "GET",
                    f"/matching/suggestions/jobs/{profile['tester'].user_id}",
                    200
                )
                
                if success and len(response) > 0:
                    top_job = response[0]
                    print(f"     {profile['name']}: Top match {top_job.get('match_percentage')}% - {top_job.get('title')}")
                    
                    # Verify score breakdown
                    breakdown = top_job.get('score_breakdown', {})
                    if len(breakdown) >= 6:
                        print(f"       Score breakdown complete: ✅")
                    else:
                        print(f"       Score breakdown incomplete: ❌ ({len(breakdown)}/6 criteria)")
        
        # Test candidate suggestions show diverse compatibility scores
        if hasattr(self, 'test_job_id') and self.test_job_id:
            success, response = self.run_test(
                "Diverse Candidate Suggestions",
                "GET",
                f"/matching/suggestions/candidates/{self.test_job_id}",
                200
            )
            
            if success:
                print(f"   Found {len(response)} total candidates")
                
                # Check for score diversity
                scores = [cand.get('compatibility_score', 0) for cand in response]
                if len(scores) > 1:
                    score_range = max(scores) - min(scores)
                    print(f"   Score range: {min(scores):.3f} to {max(scores):.3f} (range: {score_range:.3f})")
                    
                    # Good matching should show some score diversity
                    diverse_scoring = score_range > 0.1
                    print(f"   Score diversity: {'Good' if diverse_scoring else 'Limited'}")
                    
                    return diverse_scoring
        
        return len(created_profiles) > 0

    # ========== JOB FAVORITES SYSTEM TESTS ==========
    
    def test_job_favorites_crud_operations(self):
        """Test complete Job Favorites CRUD operations"""
        print("   Testing Job Favorites CRUD operations...")
        
        if not hasattr(self, 'test_job_id') or not self.test_job_id:
            print("   ⚠️ No job ID available, skipping favorites CRUD test")
            return True
        
        # Test 1: Add job to favorites (POST /api/favorites)
        favorite_data = {"job_id": self.test_job_id}
        
        success1, response1 = self.run_test(
            "Add Job to Favorites",
            "POST",
            "/favorites",
            200,
            data=favorite_data
        )
        
        if success1:
            print(f"   ✅ Job added to favorites: {response1.get('message')}")
            favorite_id = response1.get('favorite_id')
            print(f"   Favorite ID: {favorite_id}")
        else:
            print("   ❌ Failed to add job to favorites")
            return False
        
        # Test 2: Get user's favorite jobs (GET /api/favorites)
        success2, response2 = self.run_test(
            "Get User's Favorite Jobs",
            "GET",
            "/favorites",
            200
        )
        
        if success2:
            print(f"   ✅ Retrieved {len(response2)} favorite jobs")
            if len(response2) > 0:
                fav_job = response2[0]
                print(f"   First favorite: {fav_job.get('title')} at {fav_job.get('company_name')}")
                
                # Verify data enrichment
                enrichment_fields = [
                    'company_name', 'company_address', 'company_description',
                    'company_culture', 'benefits_offered', 'company_size', 'industry_sector'
                ]
                
                enriched_count = sum(1 for field in enrichment_fields if fav_job.get(field))
                print(f"   Data enrichment: {enriched_count}/{len(enrichment_fields)} fields present")
                
                # Check already_applied flag
                already_applied = fav_job.get('already_applied', False)
                print(f"   Already applied flag: {already_applied}")
                
                if enriched_count < 5:
                    print("   ❌ Insufficient data enrichment")
                    return False
        else:
            print("   ❌ Failed to retrieve favorite jobs")
            return False
        
        # Test 3: Check if job is favorited (GET /api/favorites/check/{job_id})
        success3, response3 = self.run_test(
            "Check if Job is Favorited",
            "GET",
            f"/favorites/check/{self.test_job_id}",
            200
        )
        
        if success3:
            is_favorite = response3.get('is_favorite', False)
            print(f"   ✅ Job favorite status: {is_favorite}")
            if not is_favorite:
                print("   ❌ Job should be marked as favorite")
                return False
        else:
            print("   ❌ Failed to check favorite status")
            return False
        
        # Test 4: Remove job from favorites (DELETE /api/favorites/{job_id})
        success4, response4 = self.run_test(
            "Remove Job from Favorites",
            "DELETE",
            f"/favorites/{self.test_job_id}",
            200
        )
        
        if success4:
            print(f"   ✅ Job removed from favorites: {response4.get('message')}")
        else:
            print("   ❌ Failed to remove job from favorites")
            return False
        
        # Test 5: Verify job is no longer in favorites
        success5, response5 = self.run_test(
            "Verify Job Removed from Favorites",
            "GET",
            "/favorites",
            200
        )
        
        if success5:
            remaining_favorites = len(response5)
            print(f"   ✅ Remaining favorites: {remaining_favorites}")
            
            # Check that our job is not in the list
            job_still_favorited = any(fav.get('id') == self.test_job_id for fav in response5)
            if job_still_favorited:
                print("   ❌ Job still appears in favorites after removal")
                return False
            else:
                print("   ✅ Job successfully removed from favorites")
        else:
            print("   ❌ Failed to verify job removal")
            return False
        
        return success1 and success2 and success3 and success4 and success5

    def test_favorites_error_handling(self):
        """Test error handling for favorites endpoints"""
        print("   Testing Favorites error handling...")
        
        if not hasattr(self, 'test_job_id') or not self.test_job_id:
            print("   ⚠️ No job ID available, skipping error handling test")
            return True
        
        # Test 1: Add job to favorites first
        favorite_data = {"job_id": self.test_job_id}
        success_add, _ = self.run_test(
            "Add Job to Favorites (Setup)",
            "POST",
            "/favorites",
            200,
            data=favorite_data
        )
        
        if not success_add:
            print("   ⚠️ Could not add job to favorites for error testing")
            return True
        
        # Test 2: Try to add duplicate favorite (should return 400)
        success1, response1 = self.run_test(
            "Add Duplicate Favorite (Should Fail)",
            "POST",
            "/favorites",
            400,
            data=favorite_data
        )
        
        if success1:
            print(f"   ✅ Duplicate favorite correctly rejected: {response1.get('detail')}")
        else:
            print("   ❌ Duplicate favorite should have been rejected")
            return False
        
        # Test 3: Try to remove non-existent favorite (should return 404)
        fake_job_id = "non-existent-job-id"
        success2, response2 = self.run_test(
            "Remove Non-existent Favorite (Should Fail)",
            "DELETE",
            f"/favorites/{fake_job_id}",
            404
        )
        
        if success2:
            print(f"   ✅ Non-existent favorite removal correctly rejected: {response2.get('detail')}")
        else:
            print("   ❌ Non-existent favorite removal should have returned 404")
            return False
        
        # Test 4: Try to add favorite for non-existent job (should return 404)
        fake_favorite_data = {"job_id": fake_job_id}
        success3, response3 = self.run_test(
            "Add Favorite for Non-existent Job (Should Fail)",
            "POST",
            "/favorites",
            404,
            data=fake_favorite_data
        )
        
        if success3:
            print(f"   ✅ Non-existent job favorite correctly rejected: {response3.get('detail')}")
        else:
            print("   ❌ Non-existent job favorite should have been rejected")
            return False
        
        # Cleanup: Remove the test favorite
        self.run_test(
            "Cleanup Test Favorite",
            "DELETE",
            f"/favorites/{self.test_job_id}",
            200
        )
        
        return success1 and success2 and success3

    def test_favorites_authentication_authorization(self):
        """Test authentication and authorization for favorites endpoints"""
        print("   Testing Favorites authentication and authorization...")
        
        if not hasattr(self, 'test_job_id') or not self.test_job_id:
            print("   ⚠️ No job ID available, skipping auth test")
            return True
        
        # Save current token
        original_token = self.token
        
        # Test 1: Access favorites without authentication
        self.token = None
        
        success1, response1 = self.run_test(
            "Access Favorites Without Auth (Should Fail)",
            "GET",
            "/favorites",
            401
        )
        
        if success1:
            print("   ✅ Unauthenticated access correctly rejected")
        else:
            print("   ❌ Unauthenticated access should have been rejected")
            self.token = original_token
            return False
        
        # Test 2: Add favorite without authentication
        favorite_data = {"job_id": self.test_job_id}
        success2, response2 = self.run_test(
            "Add Favorite Without Auth (Should Fail)",
            "POST",
            "/favorites",
            401,
            data=favorite_data
        )
        
        if success2:
            print("   ✅ Unauthenticated favorite addition correctly rejected")
        else:
            print("   ❌ Unauthenticated favorite addition should have been rejected")
            self.token = original_token
            return False
        
        # Restore token
        self.token = original_token
        
        # Test 3: Create employer user and test role-based access
        employer_tester = JobCiteAPITester()
        employer_tester.test_email = f"employer_auth_test_{datetime.now().strftime('%H%M%S')}@test.com"
        
        if employer_tester.test_user_registration() and employer_tester.test_employer_role_selection():
            # Test employer trying to access job seeker favorites
            success3, response3 = employer_tester.run_test(
                "Employer Access to Favorites (Should Fail)",
                "GET",
                "/favorites",
                403
            )
            
            if success3:
                print("   ✅ Employer access to job seeker favorites correctly rejected")
            else:
                print("   ❌ Employer access to job seeker favorites should have been rejected")
                return False
        else:
            print("   ⚠️ Could not create employer user for role testing")
            return True
        
        return success1 and success2 and success3

    def test_enhanced_applications_endpoint(self):
        """Test enhanced applications endpoint with job details and company info"""
        print("   Testing Enhanced Applications Endpoint...")
        
        if not hasattr(self, 'test_job_id') or not self.test_job_id:
            print("   ⚠️ No job ID available, skipping enhanced applications test")
            return True
        
        # First, ensure we have an application
        if not hasattr(self, 'test_application_id'):
            application_data = {
                "job_id": self.test_job_id,
                "message": "Test application for enhanced endpoint testing"
            }
            
            success_app, response_app = self.run_test(
                "Create Application for Enhanced Testing",
                "POST",
                "/applications",
                200,
                data=application_data
            )
            
            if success_app:
                self.test_application_id = response_app.get('id')
                print(f"   Created test application: {self.test_application_id}")
            else:
                print("   ⚠️ Could not create application for testing")
                return True
        
        # Test enhanced applications endpoint
        success, response = self.run_test(
            "Get Enhanced Application History",
            "GET",
            "/applications/my-applications",
            200
        )
        
        if success:
            print(f"   ✅ Retrieved {len(response)} applications")
            
            if len(response) > 0:
                app = response[0]
                
                # Verify required enhanced fields are present
                required_fields = [
                    'job_title', 'job_description', 'job_neighborhood', 
                    'job_type', 'salary_range', 'company_name', 'company_description'
                ]
                
                present_fields = sum(1 for field in required_fields if app.get(field))
                print(f"   Enhanced fields present: {present_fields}/{len(required_fields)}")
                
                # Print sample data
                print(f"   Job Title: {app.get('job_title')}")
                print(f"   Company: {app.get('company_name')}")
                print(f"   Neighborhood: {app.get('job_neighborhood')}")
                print(f"   Job Type: {app.get('job_type')}")
                print(f"   Salary Range: {app.get('salary_range')}")
                print(f"   Applied At: {app.get('applied_at')}")
                
                # Verify sorting by applied_at (most recent first)
                if len(response) > 1:
                    dates = [app.get('applied_at') for app in response if app.get('applied_at')]
                    if len(dates) > 1:
                        # Check if dates are in descending order (most recent first)
                        is_sorted = all(dates[i] >= dates[i+1] for i in range(len(dates)-1))
                        print(f"   Proper date sorting: {'Yes' if is_sorted else 'No'}")
                        
                        if not is_sorted:
                            print("   ❌ Applications not properly sorted by date")
                            return False
                
                if present_fields < 6:
                    print("   ❌ Insufficient enhanced fields in application history")
                    return False
                else:
                    print("   ✅ Enhanced application history working correctly")
                    return True
            else:
                print("   ⚠️ No applications found for testing")
                return True
        else:
            print("   ❌ Failed to retrieve enhanced application history")
            return False

    def test_favorites_user_isolation(self):
        """Test that favorites are properly isolated per user"""
        print("   Testing Favorites user isolation...")
        
        if not hasattr(self, 'test_job_id') or not self.test_job_id:
            print("   ⚠️ No job ID available, skipping user isolation test")
            return True
        
        # Create second job seeker user
        user2_tester = JobCiteAPITester()
        user2_tester.test_email = f"isolation_test_{datetime.now().strftime('%H%M%S')}@test.com"
        
        if not (user2_tester.test_user_registration() and user2_tester.test_role_selection()):
            print("   ⚠️ Could not create second user for isolation testing")
            return True
        
        # Create profile for second user
        profile_data = {
            "first_name": "Test",
            "last_name": "User2",
            "phone": "(514) 555-9999",
            "neighborhoods": ["Ville-Marie (Centre-Ville)"],
            "soft_skills": ["reliable"],
            "motivation_text": "Test user for isolation",
            "availability_days": ["monday"],
            "availability_hours": "flexible"
        }
        
        success_profile, _ = user2_tester.run_test(
            "Create Second User Profile",
            "POST",
            "/profiles/job-seeker",
            200,
            data=profile_data
        )
        
        if not success_profile:
            print("   ⚠️ Could not create profile for second user")
            return True
        
        # User 1 adds job to favorites
        favorite_data = {"job_id": self.test_job_id}
        success1, _ = self.run_test(
            "User 1 Add Favorite",
            "POST",
            "/favorites",
            200,
            data=favorite_data
        )
        
        if not success1:
            print("   ❌ User 1 could not add favorite")
            return False
        
        # User 1 should see the favorite
        success2, response2 = self.run_test(
            "User 1 Get Favorites",
            "GET",
            "/favorites",
            200
        )
        
        user1_favorites_count = len(response2) if success2 else 0
        print(f"   User 1 favorites: {user1_favorites_count}")
        
        # User 2 should not see User 1's favorites
        success3, response3 = user2_tester.run_test(
            "User 2 Get Favorites",
            "GET",
            "/favorites",
            200
        )
        
        user2_favorites_count = len(response3) if success3 else 0
        print(f"   User 2 favorites: {user2_favorites_count}")
        
        # User 2 adds the same job to favorites
        success4, _ = user2_tester.run_test(
            "User 2 Add Same Favorite",
            "POST",
            "/favorites",
            200,
            data=favorite_data
        )
        
        if success4:
            print("   ✅ User 2 can add same job as favorite (proper isolation)")
        else:
            print("   ❌ User 2 could not add same job as favorite")
            return False
        
        # Both users should now have 1 favorite each
        success5, response5 = self.run_test(
            "User 1 Final Favorites Check",
            "GET",
            "/favorites",
            200
        )
        
        success6, response6 = user2_tester.run_test(
            "User 2 Final Favorites Check",
            "GET",
            "/favorites",
            200
        )
        
        user1_final_count = len(response5) if success5 else 0
        user2_final_count = len(response6) if success6 else 0
        
        print(f"   Final - User 1 favorites: {user1_final_count}")
        print(f"   Final - User 2 favorites: {user2_final_count}")
        
        # Cleanup
        self.run_test("User 1 Cleanup", "DELETE", f"/favorites/{self.test_job_id}", 200)
        user2_tester.run_test("User 2 Cleanup", "DELETE", f"/favorites/{self.test_job_id}", 200)
        
        # Test passes if both users can maintain separate favorites
        isolation_working = (user1_final_count >= 1 and user2_final_count >= 1)
        
        if isolation_working:
            print("   ✅ User isolation working correctly")
        else:
            print("   ❌ User isolation not working properly")
        
        return isolation_working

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
    
    # Phase 2: Intelligent Matching Algorithm Tests
    matching_algorithm_tests = [
        ("Job Suggestions for Job Seeker", tester.test_job_suggestions_for_seeker),
        ("Candidate Suggestions for Job", employer_tester.test_candidate_suggestions_for_job),
        ("Specific Compatibility Score", tester.test_specific_compatibility_score),
        ("Montreal Geographic Matching", tester.test_montreal_geographic_matching),
        ("Weighted Scoring Algorithm", tester.test_weighted_scoring_algorithm),
        ("Filtering Already Applied Candidates", employer_tester.test_filtering_already_applied_candidates),
        ("Comprehensive Matching Workflow", tester.test_comprehensive_matching_workflow)
    ]
    
    # Job Favorites System Tests
    job_favorites_tests = [
        ("Job Favorites CRUD Operations", tester.test_job_favorites_crud_operations),
        ("Favorites Error Handling", tester.test_favorites_error_handling),
        ("Favorites Authentication & Authorization", tester.test_favorites_authentication_authorization),
        ("Enhanced Applications Endpoint", tester.test_enhanced_applications_endpoint),
        ("Favorites User Isolation", tester.test_favorites_user_isolation)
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
    
    # ========== PHASE 2: INTELLIGENT MATCHING ALGORITHM TESTS ==========
    print(f"\n🧠 Running Phase 2: Intelligent Matching Algorithm tests...")
    
    # Share job ID between testers for matching tests
    if hasattr(employer_tester, 'test_job_id'):
        tester.test_job_id = employer_tester.test_job_id
        employer_tester.test_job_id = employer_tester.test_job_id  # Ensure employer tester has it
    
    # Run matching algorithm tests
    for test_name, test_func in matching_algorithm_tests:
        print(f"\n🧠 Running {test_name} tests...")
        try:
            success = test_func()
            if not success:
                print(f"⚠️  {test_name} had failures")
        except Exception as e:
            print(f"💥 {test_name} crashed: {str(e)}")
    
    # ========== JOB FAVORITES SYSTEM TESTS ==========
    print(f"\n⭐ Running Job Favorites System tests...")
    
    # Ensure job seeker has job ID for favorites testing
    if hasattr(employer_tester, 'test_job_id'):
        tester.test_job_id = employer_tester.test_job_id
    
    # Run job favorites tests
    for test_name, test_func in job_favorites_tests:
        print(f"\n⭐ Running {test_name} tests...")
        try:
            success = test_func()
            if not success:
                print(f"⚠️  {test_name} had failures")
        except Exception as e:
            print(f"💥 {test_name} crashed: {str(e)}")
    
    # Test invalid endpoints
    print(f"\n🔍 Running Invalid Endpoints tests...")
    try:
        success = tester.test_invalid_endpoints()
        if not success:
            print(f"⚠️  Invalid Endpoints tests had failures")
    except Exception as e:
        print(f"💥 Invalid Endpoints tests crashed: {str(e)}")
    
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