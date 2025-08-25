#!/usr/bin/env python3
"""
Deployment Readiness Testing for Job Cité Backend
Tests MongoDB configuration fixes and production readiness
"""

import requests
import sys
import json
from datetime import datetime
import time

class DeploymentTester:
    def __init__(self, base_url="http://localhost:8001"):
        self.base_url = base_url
        self.api_base = f"{base_url}/api"
        self.token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_email = f"deploy_test_{datetime.now().strftime('%H%M%S')}@jobcite.com"
        self.test_password = "DeployTest2024!"

    def log(self, message, level="INFO"):
        """Log test messages"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {level}: {message}")

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None, use_api_prefix=True):
        """Run a single test"""
        if use_api_prefix:
            url = f"{self.api_base}{endpoint}"
        else:
            url = f"{self.base_url}{endpoint}"
            
        test_headers = {'Content-Type': 'application/json'}
        
        if self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'
        
        if headers:
            test_headers.update(headers)

        self.tests_run += 1
        self.log(f"Testing {name}...")
        self.log(f"URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers, timeout=10)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                self.log(f"✅ PASSED - Status: {response.status_code}", "SUCCESS")
                try:
                    response_data = response.json()
                    return True, response_data
                except:
                    return True, {}
            else:
                self.log(f"❌ FAILED - Expected {expected_status}, got {response.status_code}", "ERROR")
                try:
                    error_data = response.json()
                    self.log(f"Error: {error_data}", "ERROR")
                except:
                    self.log(f"Response text: {response.text[:200]}", "ERROR")
                return False, {}

        except requests.exceptions.ConnectionError:
            self.log(f"❌ FAILED - Connection Error: Cannot connect to {url}", "ERROR")
            return False, {}
        except requests.exceptions.Timeout:
            self.log(f"❌ FAILED - Timeout: Request to {url} timed out", "ERROR")
            return False, {}
        except Exception as e:
            self.log(f"❌ FAILED - Error: {str(e)}", "ERROR")
            return False, {}

    def test_mongodb_health_check(self):
        """Test MongoDB connection health via /health endpoint"""
        self.log("=== TESTING MONGODB CONNECTION HEALTH ===", "HEADER")
        
        # Test main health endpoint
        success1, response1 = self.run_test(
            "Main Health Endpoint",
            "GET",
            "/health",
            200,
            use_api_prefix=False
        )
        
        if success1:
            self.log(f"Service Status: {response1.get('status')}")
            self.log(f"MongoDB Status: {response1.get('mongodb')}")
            self.log(f"Database Name: {response1.get('database')}")
            
            # Verify database name is correctly configured
            db_name = response1.get('database')
            if db_name and db_name != 'test_database':
                self.log("✅ Database name properly configured (not hardcoded 'test_database')")
                db_config_ok = True
            else:
                self.log("❌ Database name issue - still using 'test_database' or not configured")
                db_config_ok = False
                
            # Verify MongoDB connection
            mongodb_status = response1.get('mongodb')
            mongodb_ok = mongodb_status == 'healthy'
            if mongodb_ok:
                self.log("✅ MongoDB connection healthy")
            else:
                self.log(f"❌ MongoDB connection issue: {mongodb_status}")
        else:
            db_config_ok = False
            mongodb_ok = False
        
        # Test API health endpoint
        success2, response2 = self.run_test(
            "API Health Endpoint",
            "GET",
            "/health",
            200
        )
        
        if success2:
            self.log(f"API Health Status: {response2.get('status')}")
        
        return success1 and success2 and db_config_ok and mongodb_ok

    def test_environment_configuration(self):
        """Test environment variable configuration"""
        self.log("=== TESTING ENVIRONMENT CONFIGURATION ===", "HEADER")
        
        # Test that the application starts and responds (indicates env vars are working)
        success1, response1 = self.run_test(
            "Application Startup Check",
            "GET",
            "/health",
            200,
            use_api_prefix=False
        )
        
        if not success1:
            self.log("❌ Application not responding - environment configuration may be broken")
            return False
        
        # Test JWT configuration by attempting registration
        success2, response2 = self.run_test(
            "JWT Configuration Test (User Registration)",
            "POST",
            "/auth/register",
            200,
            data={"email": self.test_email, "password": self.test_password}
        )
        
        if success2 and 'access_token' in response2:
            self.token = response2['access_token']
            self.user_id = response2['user']['id']
            self.log("✅ JWT configuration working - token generated successfully")
            jwt_ok = True
        else:
            self.log("❌ JWT configuration issue - token generation failed")
            jwt_ok = False
        
        # Test database operations work with new configuration
        if jwt_ok:
            success3, response3 = self.run_test(
                "Database Operations Test (Role Selection)",
                "POST",
                "/auth/select-role",
                200,
                data={"role": "job_seeker"}
            )
            
            if success3:
                self.log("✅ Database operations working with new configuration")
                db_ops_ok = True
            else:
                self.log("❌ Database operations failing with new configuration")
                db_ops_ok = False
        else:
            db_ops_ok = False
        
        return success1 and jwt_ok and db_ops_ok

    def test_core_api_functionality(self):
        """Test core API functionality"""
        self.log("=== TESTING CORE API FUNCTIONALITY ===", "HEADER")
        
        if not self.token:
            self.log("❌ No authentication token available for core API tests")
            return False
        
        # Test job seeker profile creation
        profile_data = {
            "first_name": "Deploy",
            "last_name": "Tester",
            "phone": "(514) 555-0001",
            "neighborhoods": ["Le Plateau-Mont-Royal"],
            "soft_skills": ["reliable", "motivated"],
            "motivation_text": "Testing deployment readiness for Job Cité platform",
            "availability_days": ["monday", "tuesday", "wednesday"],
            "availability_hours": "flexible",
            "work_time_preference": "partTime",
            "experiences": []
        }
        
        success1, response1 = self.run_test(
            "Job Seeker Profile Creation",
            "POST",
            "/profiles/job-seeker",
            200,
            data=profile_data
        )
        
        if success1:
            self.log("✅ Job seeker profile creation working")
            profile_ok = True
        else:
            self.log("❌ Job seeker profile creation failed")
            profile_ok = False
        
        # Test job favorites system
        # First get available jobs
        success2, jobs_response = self.run_test(
            "Get Available Jobs",
            "GET",
            "/jobs",
            200
        )
        
        favorites_ok = True
        if success2 and len(jobs_response) > 0:
            test_job_id = jobs_response[0]['id']
            
            # Test add to favorites
            success3, response3 = self.run_test(
                "Add Job to Favorites",
                "POST",
                "/favorites",
                200,
                data={"job_id": test_job_id}
            )
            
            if success3:
                self.log("✅ Job favorites system working")
                
                # Test get favorites
                success4, response4 = self.run_test(
                    "Get User Favorites",
                    "GET",
                    "/favorites",
                    200
                )
                
                if success4:
                    self.log(f"✅ Retrieved {len(response4)} favorites with data enrichment")
                else:
                    favorites_ok = False
            else:
                self.log("❌ Job favorites system failed")
                favorites_ok = False
        else:
            self.log("⚠️ No jobs available for favorites testing")
        
        # Test matching algorithm
        success5, response5 = self.run_test(
            "Job Matching Algorithm",
            "GET",
            f"/matching/suggestions/jobs/{self.user_id}",
            200
        )
        
        if success5:
            self.log(f"✅ Matching algorithm working - found {len(response5)} suggestions")
            if len(response5) > 0:
                job = response5[0]
                score = job.get('compatibility_score', 0)
                breakdown = job.get('score_breakdown', {})
                self.log(f"Top match: {score:.3f} compatibility with {len(breakdown)} criteria")
            matching_ok = True
        else:
            self.log("❌ Matching algorithm failed")
            matching_ok = False
        
        return profile_ok and favorites_ok and matching_ok

    def test_production_readiness(self):
        """Test production readiness aspects"""
        self.log("=== TESTING PRODUCTION READINESS ===", "HEADER")
        
        # Test error handling for MongoDB connection failures
        # We can't actually break the connection, but we can test invalid endpoints
        success1, response1 = self.run_test(
            "Error Handling - Invalid Job ID",
            "GET",
            "/jobs/invalid-job-id-12345",
            404
        )
        
        if success1:
            self.log("✅ Proper error handling for invalid resources")
            error_handling_ok = True
        else:
            self.log("❌ Error handling not working properly")
            error_handling_ok = False
        
        # Test that no hardcoded references remain by checking health endpoint response
        success2, response2 = self.run_test(
            "Check for Hardcoded References",
            "GET",
            "/health",
            200,
            use_api_prefix=False
        )
        
        hardcoded_check_ok = True
        if success2:
            db_name = response2.get('database', '')
            if 'test_database' in db_name.lower():
                self.log("❌ Found hardcoded 'test_database' reference")
                hardcoded_check_ok = False
            else:
                self.log("✅ No hardcoded 'test_database' references found")
        
        # Test authentication requirements
        # Save current token
        original_token = self.token
        self.token = None
        
        success3, response3 = self.run_test(
            "Authentication Required Test",
            "GET",
            "/profiles/job-seeker",
            403  # FastAPI returns 403 for missing auth, not 401
        )
        
        # Restore token
        self.token = original_token
        
        if success3:
            self.log("✅ Authentication properly required for protected endpoints")
            auth_ok = True
        else:
            self.log("❌ Authentication not properly enforced")
            auth_ok = False
        
        return error_handling_ok and hardcoded_check_ok and auth_ok

    def test_health_monitoring(self):
        """Test health monitoring endpoints"""
        self.log("=== TESTING HEALTH MONITORING ===", "HEADER")
        
        # Test main health endpoint
        success1, response1 = self.run_test(
            "Main Health Endpoint (/health)",
            "GET",
            "/health",
            200,
            use_api_prefix=False
        )
        
        main_health_ok = False
        if success1:
            status = response1.get('status')
            mongodb = response1.get('mongodb')
            database = response1.get('database')
            service = response1.get('service')
            
            self.log(f"Status: {status}")
            self.log(f"MongoDB: {mongodb}")
            self.log(f"Database: {database}")
            self.log(f"Service: {service}")
            
            if status and mongodb and database and service:
                self.log("✅ Main health endpoint provides complete status information")
                main_health_ok = True
            else:
                self.log("❌ Main health endpoint missing status information")
        
        # Test API health endpoint
        success2, response2 = self.run_test(
            "API Health Endpoint (/api/health)",
            "GET",
            "/health",
            200
        )
        
        api_health_ok = False
        if success2:
            status = response2.get('status')
            service = response2.get('service')
            
            if status and service:
                self.log("✅ API health endpoint working")
                api_health_ok = True
            else:
                self.log("❌ API health endpoint incomplete")
        
        # Test health check behavior during normal operation
        # Multiple rapid requests to ensure consistency
        health_consistency_ok = True
        for i in range(3):
            success, response = self.run_test(
                f"Health Consistency Check {i+1}",
                "GET",
                "/health",
                200,
                use_api_prefix=False
            )
            
            if not success or response.get('status') != 'healthy':
                health_consistency_ok = False
                break
            time.sleep(0.5)
        
        if health_consistency_ok:
            self.log("✅ Health endpoints consistent across multiple requests")
        else:
            self.log("❌ Health endpoints showing inconsistent results")
        
        return main_health_ok and api_health_ok and health_consistency_ok

    def run_deployment_tests(self):
        """Run all deployment readiness tests"""
        self.log("🚀 STARTING DEPLOYMENT READINESS TESTS FOR JOB CITÉ", "HEADER")
        self.log(f"Testing against: {self.base_url}", "INFO")
        
        start_time = datetime.now()
        
        # Run test suites
        test_results = {
            "MongoDB Connection Health": self.test_mongodb_health_check(),
            "Environment Configuration": self.test_environment_configuration(),
            "Core API Functionality": self.test_core_api_functionality(),
            "Production Readiness": self.test_production_readiness(),
            "Health Monitoring": self.test_health_monitoring()
        }
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # Print summary
        self.log("", "INFO")
        self.log("=" * 60, "HEADER")
        self.log("DEPLOYMENT READINESS TEST SUMMARY", "HEADER")
        self.log("=" * 60, "HEADER")
        
        passed_suites = 0
        for suite_name, result in test_results.items():
            status = "✅ PASSED" if result else "❌ FAILED"
            self.log(f"{suite_name}: {status}")
            if result:
                passed_suites += 1
        
        self.log("", "INFO")
        self.log(f"Test Suites: {passed_suites}/{len(test_results)} passed")
        self.log(f"Individual Tests: {self.tests_passed}/{self.tests_run} passed")
        self.log(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        self.log(f"Duration: {duration:.2f} seconds")
        
        overall_success = passed_suites == len(test_results)
        
        if overall_success:
            self.log("🎉 DEPLOYMENT READINESS: PASSED", "SUCCESS")
            self.log("Backend is ready for production deployment!", "SUCCESS")
        else:
            self.log("⚠️ DEPLOYMENT READINESS: ISSUES FOUND", "ERROR")
            self.log("Please address the failed tests before deployment.", "ERROR")
        
        return overall_success

if __name__ == "__main__":
    tester = DeploymentTester()
    success = tester.run_deployment_tests()
    sys.exit(0 if success else 1)