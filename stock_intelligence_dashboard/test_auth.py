"""
Test script for authentication functionality
Run this to verify the authentication system is working correctly
"""

import os
import sys
from auth import AuthenticationManager


def test_authentication():
    """Test authentication functionality"""
    
    print("=" * 60)
    print("Testing Stock Intelligence Authentication System")
    print("=" * 60)
    
    # Initialize auth manager with test file
    test_file = "test_users.json"
    auth = AuthenticationManager(users_file=test_file)
    
    print("\n[OK] Authentication manager initialized")
    
    # Test 1: Default admin account
    print("\n[Test 1] Testing default admin login...")
    if auth.authenticate("admin", "admin123"):
        print("[PASS] Default admin login successful")
    else:
        print("[FAIL] Default admin login failed")
        return False
    
    # Test 2: Invalid credentials
    print("\n[Test 2] Testing invalid credentials...")
    if not auth.authenticate("admin", "wrongpassword"):
        print("[PASS] Invalid password correctly rejected")
    else:
        print("[FAIL] Invalid password was accepted (security issue!)")
        return False
    
    # Test 3: User registration
    print("\n[Test 3] Testing user registration...")
    if auth.register_user(
        username="testuser",
        password="test123",
        email="test@example.com",
        full_name="Test User"
    ):
        print("[PASS] New user registered successfully")
    else:
        print("[FAIL] User registration failed")
        return False
    
    # Test 4: Duplicate username
    print("\n[Test 4] Testing duplicate username prevention...")
    if not auth.register_user(
        username="testuser",
        password="test456",
        email="test2@example.com",
        full_name="Test User 2"
    ):
        print("[PASS] Duplicate username correctly rejected")
    else:
        print("[FAIL] Duplicate username was accepted (data integrity issue!)")
        return False
    
    # Test 5: Login with new user
    print("\n[Test 5] Testing login with new user...")
    if auth.authenticate("testuser", "test123"):
        print("[PASS] New user login successful")
    else:
        print("[FAIL] New user login failed")
        return False
    
    # Test 6: Password change
    print("\n[Test 6] Testing password change...")
    if auth.change_password("testuser", "test123", "newpassword123"):
        print("[PASS] Password changed successfully")
    else:
        print("[FAIL] Password change failed")
        return False
    
    # Test 7: Login with new password
    print("\n[Test 7] Testing login with new password...")
    if auth.authenticate("testuser", "newpassword123"):
        print("[PASS] Login with new password successful")
    else:
        print("[FAIL] Login with new password failed")
        return False
    
    # Test 8: Old password should not work
    print("\n[Test 8] Testing old password rejection...")
    if not auth.authenticate("testuser", "test123"):
        print("[PASS] Old password correctly rejected")
    else:
        print("[FAIL] Old password still works (security issue!)")
        return False
    
    # Cleanup
    print("\n[Cleanup] Removing test files...")
    if os.path.exists(test_file):
        os.remove(test_file)
        print("[OK] Test files cleaned up")
    
    print("\n" + "=" * 60)
    print("[SUCCESS] All authentication tests passed!")
    print("=" * 60)
    
    return True


def main():
    """Main test function"""
    try:
        success = test_authentication()
        if success:
            print("\n[OK] Authentication system is working correctly!")
            print("\nYou can now run the application with:")
            print("  streamlit run app.py")
            print("\nDefault login credentials:")
            print("  Username: admin")
            print("  Password: admin123")
            sys.exit(0)
        else:
            print("\n[ERROR] Some tests failed. Please check the authentication system.")
            sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Error during testing: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
