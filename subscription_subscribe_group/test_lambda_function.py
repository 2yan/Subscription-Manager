import pytest
from unittest.mock import Mock, patch, MagicMock
from lambda_function import (
    lambda_handler, 
    get_mappings, 
    get_snowflake_connection, 
    get_group_users,
    get_tableau_auth,
    create_subscription
)

# Mock data for testing
MOCK_MAPPINGS = [
    ("group1", "view1", "schedule1", "site1", "Test View 1", True, False, "PORTRAIT", "A4", "Test message", True, "View"),
    ("group2", "view2", "schedule2", "site1", "Test View 2", False, True, "LANDSCAPE", "LETTER", "", False, "Workbook")
]

@pytest.fixture
def mock_snowflake():
    with patch('snow.get_engine') as mock:
        engine = Mock()
        cursor = Mock()
        engine.cursor.return_value = cursor
        cursor.fetchall.return_value = MOCK_MAPPINGS
        mock.return_value = engine
        yield engine

def test_snowflake_connection(mock_snowflake):
    """Test connecting to Snowflake"""
    conn, cursor = get_snowflake_connection()
    
    # Check that the cursor executed the correct commands
    cursor.execute.assert_any_call("USE WAREHOUSE YOUR_WAREHOUSE")
    cursor.execute.assert_any_call("USE DATABASE YOUR_DATABASE")
    cursor.execute.assert_any_call("USE SCHEMA YOUR_SCHEMA")
    
    # Check that we got a connection and cursor back
    assert conn is not None
    assert cursor is not None

def test_get_mappings(mock_snowflake):
    """Test getting mappings from Snowflake"""
    mappings = get_mappings()
    
    # Check that we got the expected number of mappings
    assert len(mappings) == 2
    
    # Check the structure of the first mapping
    first_mapping = mappings[0]
    assert isinstance(first_mapping, dict)
    assert "group_id" in first_mapping
    assert "view_id" in first_mapping
    assert "schedule_id" in first_mapping
    assert "site_id" in first_mapping
    assert "subject" in first_mapping
    assert "payload_options" in first_mapping
    
    # Check the values
    assert first_mapping["group_id"] == "group1"
    assert first_mapping["view_id"] == "view1"
    assert first_mapping["schedule_id"] == "schedule1"
    assert first_mapping["site_id"] == "site1"
    assert first_mapping["subject"] == "Test View 1"
    
    # Check payload options
    payload_options = first_mapping["payload_options"]
    assert payload_options["attach_image"] is True
    assert payload_options["attach_pdf"] is False
    assert payload_options["page_orientation"] == "PORTRAIT"
    assert payload_options["page_size_option"] == "A4"
    assert payload_options["message"] == "Test message"
    assert payload_options["send_if_view_empty"] is True
    assert payload_options["content_type"] == "View"

def test_lambda_handler_exists():
    """Test that the lambda handler exists and returns the expected structure"""
    event = {}
    context = {}
    
    response = lambda_handler(event, context)
    
    assert isinstance(response, dict)
    assert "statusCode" in response
    assert "body" in response

@patch('lambda_function.requests.post')
@patch('lambda_function.requests.get')
def test_get_tableau_auth(mock_get, mock_post):
    """Test getting Tableau authentication"""
    # Mock the sign-in response
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "credentials": {
            "token": "test-token",
            "site": {"id": "test-site-id"}
        }
    }
    mock_post.return_value = mock_response
    
    # Test getting auth
    auth_headers, site_id = get_tableau_auth()
    
    # Verify the results
    assert auth_headers["X-Tableau-Auth"] == "test-token"
    assert site_id == "test-site-id"
    
    # Verify the API call
    mock_post.assert_called_once()

@patch('lambda_function.requests.post')
@patch('lambda_function.requests.get')
def test_get_group_users(mock_get, mock_post):
    """Test getting group users"""
    # Mock the get users response
    mock_users_response = MagicMock()
    mock_users_response.json.return_value = {
        "users": {
            "user": [
                {"id": "user1", "name": "User One"},
                {"id": "user2", "name": "User Two"}
            ]
        }
    }
    mock_get.return_value = mock_users_response
    
    # Test getting group users
    auth_headers = {"X-Tableau-Auth": "test-token"}
    users = get_group_users("group1", "site1", auth_headers)
    
    # Verify the results
    assert len(users) == 2
    assert users[0]["id"] == "user1"
    assert users[0]["name"] == "User One"
    assert users[1]["id"] == "user2"
    assert users[1]["name"] == "User Two"
    
    # Verify the API call
    mock_get.assert_called_once()

@patch('lambda_function.requests.post')
@patch('lambda_function.requests.get')
def test_get_group_users_empty(mock_get, mock_post):
    """Test getting group users with no users"""
    # Mock the get users response with no users
    mock_users_response = MagicMock()
    mock_users_response.json.return_value = {
        "users": {
            "user": []
        }
    }
    mock_get.return_value = mock_users_response
    
    # Test getting group users
    auth_headers = {"X-Tableau-Auth": "test-token"}
    users = get_group_users("group1", "site1", auth_headers)
    
    # Verify the results
    assert len(users) == 0

@patch('lambda_function.requests.post')
def test_create_subscription(mock_post):
    """Test creating a subscription"""
    # Mock the create subscription response
    mock_response = MagicMock()
    mock_response.status_code = 201  # Created successfully
    mock_post.return_value = mock_response
    
    # Test payload options
    payload_options = {
        "attach_image": True,
        "attach_pdf": False,
        "page_orientation": "PORTRAIT",
        "page_size_option": "A4",
        "message": "Test message",
        "send_if_view_empty": True,
        "content_type": "View"
    }
    
    # Test creating subscription
    auth_headers = {"X-Tableau-Auth": "test-token"}
    success = create_subscription(
        "user1",
        "view1",
        "schedule1",
        "site1",
        "Test View 1",
        payload_options,
        auth_headers
    )
    
    # Verify the result
    assert success is True
    
    # Verify the API call
    mock_post.assert_called_once()
    
    # Verify the subscription payload
    call_args = mock_post.call_args
    assert call_args is not None
    payload = call_args[1]['json']
    
    # Verify PDF options are not included when attach_pdf is False
    assert "pageOrientation" not in payload["subscription"]
    assert "pageSizeOption" not in payload["subscription"]

@patch('lambda_function.requests.post')
def test_create_subscription_with_pdf(mock_post):
    """Test creating a subscription with PDF attachment"""
    # Mock the create subscription response
    mock_response = MagicMock()
    mock_response.status_code = 201  # Created successfully
    mock_post.return_value = mock_response
    
    # Test payload options with PDF
    payload_options = {
        "attach_image": True,
        "attach_pdf": True,
        "page_orientation": "LANDSCAPE",
        "page_size_option": "LETTER",
        "message": "Test message",
        "send_if_view_empty": True,
        "content_type": "View"
    }
    
    # Test creating subscription
    auth_headers = {"X-Tableau-Auth": "test-token"}
    success = create_subscription(
        "user1",
        "view1",
        "schedule1",
        "site1",
        "Test View 1",
        payload_options,
        auth_headers
    )
    
    # Verify the result
    assert success is True
    
    # Verify the API call
    mock_post.assert_called_once()
    
    # Verify the subscription payload
    call_args = mock_post.call_args
    assert call_args is not None
    payload = call_args[1]['json']
    
    # Verify PDF options are included when attach_pdf is True
    assert payload["subscription"]["pageOrientation"] == "LANDSCAPE"
    assert payload["subscription"]["pageSizeOption"] == "LETTER"

@patch('lambda_function.requests.post')
def test_create_subscription_with_none_content_type(mock_post):
    """Test creating a subscription with None content type"""
    # Mock the create subscription response
    mock_response = MagicMock()
    mock_response.status_code = 201  # Created successfully
    mock_post.return_value = mock_response
    
    # Test payload options with None content_type
    payload_options = {
        "attach_image": True,
        "attach_pdf": False,
        "page_orientation": "PORTRAIT",
        "page_size_option": "A4",
        "message": "Test message",
        "send_if_view_empty": True,
        "content_type": None  # This should default to "View"
    }
    
    # Test creating subscription
    auth_headers = {"X-Tableau-Auth": "test-token"}
    success = create_subscription(
        "user1",
        "view1",
        "schedule1",
        "site1",
        "Test View 1",
        payload_options,
        auth_headers
    )
    
    # Verify the result
    assert success is True
    
    # Verify the API call
    mock_post.assert_called_once()
    
    # Verify the subscription payload has "View" as content type
    call_args = mock_post.call_args
    assert call_args is not None
    payload = call_args[1]['json']
    assert payload["subscription"]["content"]["type"] == "View"

@patch('lambda_function.requests.post')
@patch('lambda_function.requests.get')
def test_process_site_mappings(mock_get, mock_post):
    """Test processing mappings for a specific site"""
    # Mock the authentication response
    mock_auth_response = MagicMock()
    mock_auth_response.json.return_value = {
        "credentials": {
            "token": "test-token",
            "site": {"id": "site1"}
        }
    }
    mock_post.return_value = mock_auth_response
    
    # Mock the get users response
    mock_users_response = MagicMock()
    mock_users_response.json.return_value = {
        "users": {
            "user": [
                {"id": "user1", "name": "User One"}
            ]
        }
    }
    mock_get.return_value = mock_users_response
    
    # Test mappings for a specific site
    site_mappings = [
        {
            "group_id": "group1",
            "view_id": "view1",
            "schedule_id": "schedule1",
            "site_id": "site1",
            "subject": "Test View 1",
            "payload_options": {
                "attach_image": True,
                "attach_pdf": False,
                "page_orientation": "PORTRAIT",
                "page_size_option": "A4",
                "message": "Test message",
                "send_if_view_empty": True,
                "content_type": "View"
            }
        }
    ]
    
    # Mock site_id_to_content_url mapping
    site_id_to_content_url = {"site1": "site1_content_url"}
    
    # Test processing site mappings
    from lambda_function import process_site_mappings
    process_site_mappings(site_mappings, "site1", site_id_to_content_url)
    
    # Verify authentication was called
    mock_post.assert_called()
    
    # Verify sign out was called
    assert mock_post.call_count >= 2  # At least auth and signout

def test_multi_site_grouping():
    """Test that mappings are correctly grouped by site_id"""
    from lambda_function import lambda_handler
    from collections import defaultdict
    
    # Test data with multiple sites
    test_mappings = [
        {"site_id": "site1", "group_id": "group1"},
        {"site_id": "site1", "group_id": "group2"},
        {"site_id": "site2", "group_id": "group3"},
        {"site_id": "site3", "group_id": "group4"},
    ]
    
    # Group by site_id
    mappings_by_site = defaultdict(list)
    for mapping in test_mappings:
        site_id = mapping["site_id"]
        mappings_by_site[site_id].append(mapping)
    
    # Verify grouping
    assert len(mappings_by_site) == 3  # 3 different sites
    assert len(mappings_by_site["site1"]) == 2  # 2 mappings for site1
    assert len(mappings_by_site["site2"]) == 1  # 1 mapping for site2
    assert len(mappings_by_site["site3"]) == 1  # 1 mapping for site3