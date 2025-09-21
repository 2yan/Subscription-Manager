import requests
from get_credentials import get_tableau_creds
import pytest

def test_tableau_sign_in_and_list_sites():
    """
    Test signing into Tableau and retrieving a list of sites using the real API.
    """
    creds = get_tableau_creds()
    server = creds["server"]
    username = creds["username"]
    password = creds["password"]
    api_version = "3.23"

    # Sign in to Tableau
    signin_url = f"{server}/api/{api_version}/auth/signin"
    payload = {
        "credentials": {
            "name": username,
            "password": password,
            "site": {"contentUrl": ""}  # Default site
        }
    }
    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    
    response = requests.post(signin_url, json=payload, headers=headers)
    response.raise_for_status()
    
    credentials = response.json()["credentials"]
    token = credentials["token"]
    print(f"Signed in successfully. Token: {token[:8]}... (truncated)")

    # List sites
    list_sites_url = f"{server}/api/{api_version}/sites"
    headers["X-Tableau-Auth"] = token
    response = requests.get(list_sites_url, headers=headers)
    response.raise_for_status()
    
    sites = response.json()["sites"]["site"]
    print(f"Found {len(sites)} sites:")
    for site in sites:
        print(f"- Name: {site['name']}, ID: {site['id']}, Content URL: {site['contentUrl']}")
    
    assert len(sites) > 0, "Should find at least one site"

    # Sign out
    signout_url = f"{server}/api/{api_version}/auth/signout"
    response = requests.post(signout_url, headers={"X-Tableau-Auth": token})
    print("Signed out of Tableau.")

if __name__ == "__main__":
    test_tableau_sign_in_and_list_sites() 