import pytest
from get_credentials import get_tableau_creds

def test_get_tableau_creds_structure():
    """Test that get_tableau_creds returns the expected structure"""
    try:
        creds = get_tableau_creds()
        
        # Check that we got a dictionary
        assert isinstance(creds, dict), "Credentials should be a dictionary"
        
        # Check for required fields
        required_fields = ["server", "username", "password"]
        for field in required_fields:
            assert field in creds, f"Missing required field: {field}"
            assert creds[field] is not None, f"Field {field} should not be None"
            assert creds[field] != "", f"Field {field} should not be empty"
        
        # Check that server is a valid URL
        assert creds["server"].startswith("http"), "Server should be a valid URL"
        
        print(f"Successfully retrieved credentials for server: {creds['server']}")
        print(f"Username: {creds['username']}")
        print(f"Password: {'*' * len(creds['password'])}")  # Hide password in output
        
    except Exception as e:
        pytest.fail(f"Failed to get credentials: {str(e)}")

def test_get_tableau_creds_consistency():
    """Test that get_tableau_creds returns consistent results"""
    try:
        creds1 = get_tableau_creds()
        creds2 = get_tableau_creds()
        
        # Should return the same credentials
        assert creds1 == creds2, "Credentials should be consistent between calls"
        
        print("Credentials are consistent between calls")
        
    except Exception as e:
        pytest.fail(f"Failed to get consistent credentials: {str(e)}")

def test_get_tableau_creds_required_values():
    """Test that credentials have the expected values"""
    try:
        creds = get_tableau_creds()
        
        # Check that server is a valid Tableau server
        assert "tableau" in creds["server"].lower(), "Should be using a Tableau server"
        
        # Check that username and password are not test values
        assert creds["username"] != "test_user", "Should not be using test username"
        assert creds["password"] != "test_password", "Should not be using test password"
        
        print("Credentials appear to be real (not test values)")
        
    except Exception as e:
        pytest.fail(f"Failed to validate credential values: {str(e)}")

if __name__ == "__main__":
    print("=== Testing get_credentials functionality ===")
    
    # Run the tests
    test_get_tableau_creds_structure()
    test_get_tableau_creds_consistency()
    test_get_tableau_creds_required_values()
    
    print("All credential tests passed!") 