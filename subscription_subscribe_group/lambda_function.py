import json
import snow
import requests
from get_credentials import get_tableau_creds
from collections import defaultdict

# Tableau credentials and settings
creds = get_tableau_creds()
TABLEAU_SERVER = creds["server"]
USERNAME = creds["username"]
PASSWORD = creds["password"]
API_VERSION = "3.23"  # Update this to match your Tableau Server version


def fetch_site_id_to_content_url():
    """Fetch all Tableau sites and build a mapping of site_id to contentUrl."""
    signin_url = f"{TABLEAU_SERVER}/api/{API_VERSION}/auth/signin"
    payload = {
        "credentials": {
            "name": USERNAME,
            "password": PASSWORD,
            "site": {"contentUrl": ""},  # Default site
        }
    }
    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    response = requests.post(signin_url, json=payload, headers=headers)
    response.raise_for_status()
    token = response.json()["credentials"]["token"]
    # List sites
    list_sites_url = f"{TABLEAU_SERVER}/api/{API_VERSION}/sites"
    headers["X-Tableau-Auth"] = token
    response = requests.get(list_sites_url, headers=headers)
    response.raise_for_status()
    sites = response.json()["sites"]["site"]
    # Sign out
    signout_url = f"{TABLEAU_SERVER}/api/{API_VERSION}/auth/signout"
    requests.post(signout_url, headers={"X-Tableau-Auth": token})
    # Build mapping
    return {site["id"]: site["contentUrl"] for site in sites}


def get_tableau_auth(site_content_url=""):
    """Get authentication token and headers for Tableau API for a specific site"""
    print(f"Signing in to Tableau server for site contentUrl: '{site_content_url}'")
    payload = {
        "credentials": {
            "name": USERNAME,
            "password": PASSWORD,
            "site": {"contentUrl": site_content_url},
        }
    }
    url = f"{TABLEAU_SERVER}/api/{API_VERSION}/auth/signin"
    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    response = requests.post(url, json=payload, headers=headers)
    response.raise_for_status()
    creds = response.json()["credentials"]
    token = creds["token"]
    site_id = creds["site"]["id"]
    auth_headers = {
        "X-Tableau-Auth": token,
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    return auth_headers, site_id


def sign_out_tableau(auth_headers):
    """Sign out from Tableau"""
    url = f"{TABLEAU_SERVER}/api/{API_VERSION}/auth/signout"
    requests.post(url, headers=auth_headers)
    print("Signed out of Tableau server")


def get_group_users(group_id, site_id, auth_headers):
    """Get all users in a Tableau group"""
    print(f"Getting users for group {group_id} in site {site_id}")
    url = f"{TABLEAU_SERVER}/api/{API_VERSION}/sites/{site_id}/groups/{group_id}/users"
    response = requests.get(url, headers=auth_headers)
    response.raise_for_status()
    users = []
    for user in response.json()["users"]["user"]:
        users.append({"id": user["id"], "name": user["name"]})
    return users


def create_subscription(
    user_id, view_id, schedule_id, site_id, subject, payload_options, auth_headers
):
    """Create a subscription for a user to a view with custom payload options"""
    print(f"Creating subscription for user {user_id} to view {view_id}")

    # Ensure content_type is valid
    content_type = payload_options.get("content_type")
    if not content_type or str(content_type).lower() == "none":
        content_type = "View"

    subscription_payload = {
        "subscription": {
            "subject": subject,
            "attachImage": payload_options.get("attach_image", False),
            "attachPdf": payload_options.get("attach_pdf", False),
            "message": payload_options.get("message", ""),
            "content": {
                "id": view_id,
                "type": content_type,
                "sendIfViewEmpty": payload_options.get("send_if_view_empty", False),
            },
            "schedule": {"id": schedule_id},
            "user": {"id": user_id},
        }
    }

    # Add PDF options only if attachPdf is True
    if payload_options.get("attach_pdf", False):
        subscription_payload["subscription"].update(
            {
                "pageOrientation": payload_options.get("page_orientation", "PORTRAIT"),
                "pageSizeOption": payload_options.get("page_size_option", "A4"),
            }
        )

    url = f"{TABLEAU_SERVER}/api/{API_VERSION}/sites/{site_id}/subscriptions"
    response = requests.post(url, json=subscription_payload, headers=auth_headers)
    if response.status_code != 201:
        print(f"Failed to create subscription :")
        print(response.text)
        print(f"Subscription payload: {subscription_payload}")
    return response.status_code == 201  # 201 means created successfully


def get_snowflake_connection():
    """Get a connection to Snowflake"""
    print("Connecting to Snowflake")
    conn = snow.get_engine(role="YOUR_DATABASE_ROLE")
    cursor = conn.cursor()

    try:
        cursor.execute("USE WAREHOUSE YOUR_WAREHOUSE")
        cursor.execute("USE DATABASE YOUR_DATABASE")
        cursor.execute("USE SCHEMA YOUR_SCHEMA")
        return conn, cursor
    except Exception as e:
        print(f"Error connecting to Snowflake: {str(e)}")
        if cursor:
            cursor.close()
        if conn:
            conn.close()
        raise e


def get_mappings():
    """Get all group-to-report mappings from Snowflake"""
    print("Getting mappings from Snowflake")
    conn = None
    cursor = None

    try:
        conn, cursor = get_snowflake_connection()

        query = """
        SELECT 
            GROUP_ID,
            VIEW_ID,
            SCHEDULE_ID,
            SITE_ID,
            SUBJECT,
            ATTACH_IMAGE,
            ATTACH_PDF,
            PAGE_ORIENTATION,
            PAGE_SIZE_OPTION,
            MESSAGE,
            SEND_IF_VIEW_EMPTY,
            CONTENT_TYPE
        FROM MAPPING
        """

        cursor.execute(query)
        mappings = cursor.fetchall()

        # Convert to list of dictionaries for easier handling
        result = []
        for mapping in mappings:
            result.append(
                {
                    "group_id": mapping[0],
                    "view_id": mapping[1],
                    "schedule_id": mapping[2],
                    "site_id": mapping[3],
                    "subject": mapping[4],
                    "payload_options": {
                        "attach_image": mapping[5],
                        "attach_pdf": mapping[6],
                        "page_orientation": mapping[7],
                        "page_size_option": mapping[8],
                        "message": mapping[9],
                        "send_if_view_empty": mapping[10],
                        "content_type": mapping[11],
                    },
                }
            )

        return result

    except Exception as e:
        print(f"Error getting mappings: {str(e)}")
        raise e

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
            print("Snowflake connection closed")


def process_site_mappings(mappings_for_site, site_id, site_id_to_content_url):
    """Process all mappings for a specific site"""
    print(f"Processing {len(mappings_for_site)} mappings for site {site_id}")

    # Get authentication for this specific site
    site_content_url = site_id_to_content_url.get(site_id, "")
    auth_headers, authenticated_site_id = get_tableau_auth(site_content_url)

    conn, cursor = get_snowflake_connection()

    # Get the existing subscriptions to check against new subscriptions
    cursor.execute(
        """
        SELECT
            user_id
            , schedule_id
            , content_id
                FROM YOUR_DATABASE.YOUR_SCHEMA.subscriptions
        """
    )

    existing_subs = cursor.fetchall()

    try:
        # Process each mapping for this site
        for mapping in mappings_for_site:

            # Get all users in the group
            users = get_group_users(mapping["group_id"], site_id, auth_headers)
            print(f"Found {len(users)} users in group {mapping['group_id']}")

            # Create subscriptions for each user
            for user in users:

                # Check to make sure that the subscription does not already exist
                if (
                    user["id"],
                    mapping["schedule_id"],
                    mapping["view_id"],
                ) not in existing_subs:

                    success = create_subscription(
                        user["id"],
                        mapping["view_id"],
                        mapping["schedule_id"],
                        site_id,
                        mapping["subject"],
                        mapping["payload_options"],
                        auth_headers,
                    )
                    if success:
                        print(
                            f"Created subscription for user {user['name']} to view {mapping['view_id']}"
                        )
                    else:
                        print(
                            f"Failed to create subscription for user {user['name']} to view {mapping['view_id']}"
                        )

                # This means that the subscription already exists
                else:
                    print(
                        f"Subscription already exists for {user['name']} to view {mapping['view_id']}"
                    )
                    continue

    finally:
        # Always sign out of Tableau for this site
        sign_out_tableau(auth_headers)


def lambda_handler(event, context):
    try:
        # Fetch all Tableau sites and build mapping
        site_id_to_content_url = fetch_site_id_to_content_url()
        print(f"Site ID to contentUrl mapping: {site_id_to_content_url}")
        # Get all mappings
        mappings = get_mappings()
        print(f"Found {len(mappings)} mappings")

        # Group mappings by site_id
        mappings_by_site = defaultdict(list)
        for mapping in mappings:
            site_id = mapping["site_id"]
            mappings_by_site[site_id].append(mapping)

        print(f"Grouped mappings into {len(mappings_by_site)} sites")

        # Process each site separately
        for site_id, site_mappings in mappings_by_site.items():
            try:
                process_site_mappings(site_mappings, site_id, site_id_to_content_url)
            except Exception as e:
                print(f"Error processing site {site_id}: {str(e)}")
                # Continue with other sites even if one fails
                continue

        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "OPTIONS,GET,POST",
                "Access-Control-Allow-Headers": "Content-Type",
            },
            "body": json.dumps(
                f"Successfully processed {len(mappings)} mappings across {len(mappings_by_site)} sites"
            ),
        }

    except Exception as e:
        print(f"Error: {str(e)}")
        return {"statusCode": 400, "body": json.dumps(f"Error: {str(e)}")}
