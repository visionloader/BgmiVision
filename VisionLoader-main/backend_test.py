import requests
import sys
import json
from datetime import datetime

class VisionKeyStoreAPITester:
    def __init__(self, base_url="https://keyvault-23.preview.emergentagent.com"):
        self.base_url = base_url
        self.user_token = None
        self.admin_token = None
        self.test_user_id = None
        self.test_order_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
        
        result = {
            "test": name,
            "status": "PASS" if success else "FAIL",
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        status_icon = "✅" if success else "❌"
        print(f"{status_icon} {name}: {details}")
        return success

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None, auth_token=None):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if headers:
            test_headers.update(headers)
        
        if auth_token:
            test_headers['Authorization'] = f'Bearer {auth_token}'

        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=10)
            elif method == 'PATCH':
                response = requests.patch(url, json=data, headers=test_headers, timeout=10)

            success = response.status_code == expected_status
            
            if success:
                try:
                    response_data = response.json()
                    details = f"Status: {response.status_code}"
                    return self.log_test(name, True, details), response_data
                except:
                    return self.log_test(name, True, f"Status: {response.status_code}"), {}
            else:
                try:
                    error_data = response.json()
                    details = f"Expected {expected_status}, got {response.status_code} - {error_data.get('detail', 'Unknown error')}"
                except:
                    details = f"Expected {expected_status}, got {response.status_code}"
                return self.log_test(name, False, details), {}

        except Exception as e:
            return self.log_test(name, False, f"Network error: {str(e)}"), {}

    def test_user_registration(self):
        """Test user registration"""
        test_user = {
            "username": f"testuser_{datetime.now().strftime('%H%M%S')}",
            "email": f"test_{datetime.now().strftime('%H%M%S')}@example.com",
            "password": "TestPass123!"
        }
        
        success, response = self.run_test(
            "User Registration",
            "POST",
            "auth/register",
            200,
            data=test_user
        )
        
        if success and 'token' in response:
            self.user_token = response['token']
            self.test_user_id = response['user']['id']
            return True
        return False

    def test_user_login(self):
        """Test user login with valid credentials"""
        login_data = {
            "email": f"test_{datetime.now().strftime('%H%M%S')}@example.com",
            "password": "TestPass123!"
        }
        
        success, response = self.run_test(
            "User Login (New User)",
            "POST",
            "auth/login",
            200,
            data=login_data
        )
        return success

    def test_admin_login(self):
        """Test admin login"""
        admin_data = {
            "email": "admin@visionkey.com",
            "password": "admin123"
        }
        
        success, response = self.run_test(
            "Admin Login",
            "POST",
            "auth/login",
            200,
            data=admin_data
        )
        
        if success and 'token' in response:
            self.admin_token = response['token']
            return True
        return False

    def test_get_me(self):
        """Test get current user"""
        if not self.user_token:
            return self.log_test("Get Current User", False, "No user token available")
        
        success, response = self.run_test(
            "Get Current User",
            "GET",
            "auth/me",
            200,
            auth_token=self.user_token
        )
        return success

    def test_available_keys(self):
        """Test get available keys count"""
        success, response = self.run_test(
            "Get Available Keys Count",
            "GET",
            "keys/available-count",
            200
        )
        
        if success and 'DAY' in response and 'WEEK' in response:
            return self.log_test("Available Keys Format", True, f"DAY: {response['DAY']}, WEEK: {response['WEEK']}")
        return self.log_test("Available Keys Format", False, "Invalid response format")

    def test_admin_key_upload(self):
        """Test admin key upload"""
        if not self.admin_token:
            return self.log_test("Admin Key Upload", False, "No admin token available")
        
        test_keys = {
            "keys": ["Vision_Day_TEST001", "Vision_Day_TEST002", "Vision_Day_TEST003"],
            "plan_type": "DAY"
        }
        
        success, response = self.run_test(
            "Admin Key Upload (Day Keys)",
            "POST",
            "admin/keys/upload",
            200,
            data=test_keys,
            auth_token=self.admin_token
        )
        
        if success:
            # Upload week keys too
            week_keys = {
                "keys": ["Vision_Week_TEST001", "Vision_Week_TEST002"],
                "plan_type": "WEEK"
            }
            
            success2, response2 = self.run_test(
                "Admin Key Upload (Week Keys)",
                "POST",
                "admin/keys/upload",
                200,
                data=week_keys,
                auth_token=self.admin_token
            )
            return success and success2
        
        return success

    def test_admin_get_keys(self):
        """Test admin get all keys"""
        if not self.admin_token:
            return self.log_test("Admin Get Keys", False, "No admin token available")
        
        success, response = self.run_test(
            "Admin Get All Keys",
            "GET",
            "admin/keys",
            200,
            auth_token=self.admin_token
        )
        return success

    def test_admin_stats(self):
        """Test admin statistics"""
        if not self.admin_token:
            return self.log_test("Admin Stats", False, "No admin token available")
        
        success, response = self.run_test(
            "Admin Statistics",
            "GET",
            "admin/stats",
            200,
            auth_token=self.admin_token
        )
        
        if success:
            required_fields = ['total_revenue', 'today_revenue', 'today_orders', 'total_users', 'active_keys', 'unused_keys']
            missing_fields = [field for field in required_fields if field not in response]
            
            if not missing_fields:
                return self.log_test("Admin Stats Format", True, f"All required fields present")
            else:
                return self.log_test("Admin Stats Format", False, f"Missing fields: {missing_fields}")
        
        return success

    def test_admin_orders(self):
        """Test admin get all orders"""
        if not self.admin_token:
            return self.log_test("Admin Get Orders", False, "No admin token available")
        
        success, response = self.run_test(
            "Admin Get All Orders",
            "GET",
            "admin/orders",
            200,
            auth_token=self.admin_token
        )
        return success

    def test_admin_users(self):
        """Test admin get all users"""
        if not self.admin_token:
            return self.log_test("Admin Get Users", False, "No admin token available")
        
        success, response = self.run_test(
            "Admin Get All Users",
            "GET",
            "admin/users",
            200,
            auth_token=self.admin_token
        )
        return success

    def test_create_order(self):
        """Test create order (without payment completion)"""
        if not self.user_token:
            return self.log_test("Create Order", False, "No user token available")
        
        order_data = {"plan_type": "DAY"}
        
        success, response = self.run_test(
            "Create Order (Day Key)",
            "POST",
            "orders/create",
            200,
            data=order_data,
            auth_token=self.user_token
        )
        
        if success and 'id' in response:
            self.test_order_id = response['id']
            return self.log_test("Order Creation Details", True, f"Order ID: {response['id'][:8]}...")
        
        return success

    def test_verify_order(self):
        """Test order verification"""
        if not self.user_token or not self.test_order_id:
            return self.log_test("Verify Order", False, "No user token or order ID available")
        
        success, response = self.run_test(
            "Verify Order Status",
            "GET",
            f"orders/verify/{self.test_order_id}",
            200,
            auth_token=self.user_token
        )
        return success

    def test_user_dashboard(self):
        """Test user dashboard"""
        if not self.user_token:
            return self.log_test("User Dashboard", False, "No user token available")
        
        success, response = self.run_test(
            "User Dashboard",
            "GET",
            "user/dashboard",
            200,
            auth_token=self.user_token
        )
        
        if success and 'purchases' in response:
            return self.log_test("Dashboard Format", True, f"Purchases count: {len(response['purchases'])}")
        
        return success

    def test_invalid_endpoints(self):
        """Test invalid endpoints return proper errors"""
        # Test invalid login
        invalid_login = {
            "email": "invalid@example.com",
            "password": "wrongpassword"
        }
        
        success, response = self.run_test(
            "Invalid Login Credentials",
            "POST",
            "auth/login",
            401,
            data=invalid_login
        )
        
        # Test unauthorized access
        success2, response2 = self.run_test(
            "Unauthorized Admin Access",
            "GET",
            "admin/stats",
            401
        )
        
        return success and success2

def main():
    print("🚀 Starting Vision Key Store API Testing...")
    print("=" * 60)
    
    tester = VisionKeyStoreAPITester()
    
    # Test sequence
    test_sequence = [
        ("User Registration", tester.test_user_registration),
        ("Admin Login", tester.test_admin_login),
        ("Get Current User", tester.test_get_me),
        ("Available Keys", tester.test_available_keys),
        ("Admin Key Upload", tester.test_admin_key_upload),
        ("Admin Get Keys", tester.test_admin_get_keys),
        ("Admin Statistics", tester.test_admin_stats),
        ("Admin Orders", tester.test_admin_orders),
        ("Admin Users", tester.test_admin_users),
        ("Create Order", tester.test_create_order),
        ("Verify Order", tester.test_verify_order),
        ("User Dashboard", tester.test_user_dashboard),
        ("Invalid Endpoints", tester.test_invalid_endpoints),
    ]
    
    print("\n📋 Running Backend API Tests:")
    print("-" * 40)
    
    for test_name, test_func in test_sequence:
        try:
            test_func()
        except Exception as e:
            tester.log_test(test_name, False, f"Exception: {str(e)}")
    
    # Print summary
    print("\n" + "=" * 60)
    print(f"📊 TEST SUMMARY")
    print("=" * 60)
    print(f"Total Tests: {tester.tests_run}")
    print(f"Passed: {tester.tests_passed}")
    print(f"Failed: {tester.tests_run - tester.tests_passed}")
    print(f"Success Rate: {(tester.tests_passed/tester.tests_run*100):.1f}%")
    
    # Print failed tests
    failed_tests = [test for test in tester.test_results if test['status'] == 'FAIL']
    if failed_tests:
        print(f"\n❌ FAILED TESTS ({len(failed_tests)}):")
        print("-" * 40)
        for test in failed_tests:
            print(f"• {test['test']}: {test['details']}")
    
    # Save detailed results
    with open('/app/backend_test_results.json', 'w') as f:
        json.dump({
            'summary': {
                'total_tests': tester.tests_run,
                'passed_tests': tester.tests_passed,
                'failed_tests': tester.tests_run - tester.tests_passed,
                'success_rate': round(tester.tests_passed/tester.tests_run*100, 1)
            },
            'test_results': tester.test_results,
            'timestamp': datetime.now().isoformat()
        }, f, indent=2)
    
    print(f"\n💾 Detailed results saved to: /app/backend_test_results.json")
    
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())