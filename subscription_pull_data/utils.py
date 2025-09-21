import requests
import logging

from time import sleep
from get_credentials import get_tableau_creds

logger = logging.getLogger()
logger.setLevel("INFO")


creds = get_tableau_creds()

TABLEAU_SERVER = creds["server"]
USERNAME = creds["username"]
PASSWORD = creds["password"]
SITE_CONTENT_URL = "YOUR_DEFAULT_SITE"  # Default site
API_VERSION = "3.23"  # Update this to match your Tableau Server version


class TableauSession:
    def __init__(self, content_url=SITE_CONTENT_URL, server=TABLEAU_SERVER):
        self.server = server
        self.token = None
        self.site_id = None
        self.user_id = None
        self.headers = {}
        self.content_url = content_url
        self.sign_in()

    def sign_in(self):
        payload = {
            "credentials": {
                "name": USERNAME,
                "password": PASSWORD,
                "site": {"contentUrl": self.content_url},
            }
        }
        url = f"{TABLEAU_SERVER}/api/{API_VERSION}/auth/signin"
        headers = {"Accept": "application/json", "Content-Type": "application/json"}

        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()

        creds = response.json()["credentials"]
        self.token = creds["token"]
        self.site_id = creds["site"]["id"]
        self.user_id = creds.get("user", {}).get("id")
        self.headers = {
            "X-Tableau-Auth": self.token,
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
        logger.info("Signed in to Tableau server")

    def sign_out(self):
        url = f"{TABLEAU_SERVER}/api/{API_VERSION}/auth/signout"
        requests.post(url, headers=self.headers)
        return "Signed out of Tableau server"

    def get_server_groups(self):

        url = f"{TABLEAU_SERVER}/api/{API_VERSION}/sites/{self.site_id}/groups"

        try:
            response = requests.get(url, headers=self.headers)

        except Exception as e:
            logger.info(f"Error: {e}")

        finally:
            if "error" not in response.json().keys():
                return [
                    {
                        "group_id": g["id"],
                        "group_name": g["name"],
                        "server": self.server,
                        "site_id": self.site_id,
                    }
                    for g in response.json()["groups"]["group"]
                ]

            else:
                return response.json()

    def get_schedules(self):
        url = f"{TABLEAU_SERVER}/api/{API_VERSION}/schedules"

        try:
            response = requests.get(url, headers=self.headers)

        except Exception as e:
            logger.info(f"Error: {e}")

        finally:
            if "error" not in response.json().keys():
                schedules = []
                for schedule in response.json()["schedules"]["schedule"]:
                    if schedule["type"] == "Subscription":
                        schedules.append(
                            {
                                "schedule_id": schedule["id"],
                                "schedule_name": schedule["name"],
                                "server": self.server,
                                "site_id": self.site_id,
                            }
                        )
                return schedules
            else:
                return response.json()

    def get_all_sites(self):

        url = f"{TABLEAU_SERVER}/api/{API_VERSION}/sites"
        try:
            response = requests.get(url, headers=self.headers)

        except Exception as e:
            logger.info(f"Error: {e}")

        finally:
            if "error" not in response.json().keys():
                return [
                    {
                        "server": self.server,
                        "site_id": s["id"],
                        "site_name": s["name"],
                    }
                    for s in response.json()["sites"]["site"]
                ]

            else:
                return response.json()

    def get_server_subscriptions_names(self, testing=False):
        """
        The testing parameter makes sure that we don't run the entire function during for the testing suite, and is not to be used
        when running the function in the application
        """

        try:

            page_size = 100  # The number of users per page
            page_number = 1  # The first page of the results that we will receive
            total_returned = 0
            done = False
            subs = []

            while not done:

                url = f"{TABLEAU_SERVER}/api/{API_VERSION}/sites/{self.site_id}/subscriptions?pageSize={page_size}&pageNumber={page_number}"
                response = requests.get(url, headers=self.headers)

                total_available = int(response.json()["pagination"]["totalAvailable"])
                page_number += 1
                total_returned += page_size

                for sub in response.json()["subscriptions"]["subscription"]:
                    subs.append(
                        {
                            "subscription_id": sub["id"],
                            "subject": sub.get("subject", ""),
                            "user_id": sub["user"]["id"],
                            "schedule_id": sub["schedule"]["id"],
                            "content_id": sub["content"]["id"],
                            "content_type": sub["content"]["type"],
                            "server": self.server,
                            "site_id": self.site_id,
                        }
                    )

                if total_returned >= total_available or testing == True:
                    done = True

            return subs

        except Exception as e:
            logging.info(f"Error: {e}")
            return response.json()

    def get_server_views(self, testing=False):

        try:

            page_size = 100  # The number of users per page
            page_number = 1  # The first page of the results that we will receive
            total_returned = 0
            done = False
            views = []

            while not done:

                url = f"{TABLEAU_SERVER}/api/{API_VERSION}/sites/{self.site_id}/views?pageSize={page_size}&pageNumber={page_number}"
                response = requests.get(url, headers=self.headers)

                total_available = int(response.json()["pagination"]["totalAvailable"])
                page_number += 1
                total_returned += page_size

                for v in response.json()["views"]["view"]:
                    views.append(
                        {
                            "view_id": v["id"],
                            "view_name": v["name"],
                            "workbook_id": v["workbook"]["id"],
                            "content_url": v["contentUrl"],
                            "server": self.server,
                            "site_id": self.site_id,
                        }
                    )

                if total_returned >= total_available or testing == True:
                    done = True

            return views

        except Exception as e:
            logger.info(f"Error: {e}")
            return response.json()

    def get_server_workbooks(self, testing=False):

        try:

            page_size = 100  # The number of users per page
            page_number = 1  # The first page of the results that we will receive
            total_returned = 0
            done = False
            workbooks = []

            while not done:

                url = f"{TABLEAU_SERVER}/api/{API_VERSION}/sites/{self.site_id}/users/{self.user_id}/workbooks?pageSize={page_size}&pageNumber={page_number}"
                response = requests.get(url, headers=self.headers)

                total_available = int(response.json()["pagination"]["totalAvailable"])
                page_number += 1
                total_returned += page_size

                for wb in response.json()["workbooks"]["workbook"]:
                    workbooks.append(
                        {
                            "workbook_id": wb["id"],
                            "workbook_name": wb["name"],
                            "server": self.server,
                            "site_id": self.site_id,
                        }
                    )

                if total_returned >= total_available or testing == True:
                    done = True

            return workbooks

        except Exception as e:
            logger.info(f"Error: {e}")
            return response.json()

    def get_site_users(self, testing=False):
        """
        The testing parameter makes sure that we don't run the entire function during for the testing suite, and is not to be used
        when running the function in the application
        """
        # Used the pagination example from the following link
        # https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_concepts_paging.htm#python-example-for-paging

        try:

            page_size = 100  # The number of users per page
            page_number = 1  # The first page of the results that we will receive
            total_returned = 0
            done = False
            users = []

            while not done:

                url = f"{TABLEAU_SERVER}/api/{API_VERSION}/sites/{self.site_id}/users?pageSize={page_size}&pageNumber={page_number}"
                response = requests.get(url, headers=self.headers)

                total_available = int(response.json()["pagination"]["totalAvailable"])
                page_number += 1
                total_returned += page_size

                # This hated list comprehension for some reason
                for user in response.json()["users"]["user"]:
                    users.append(
                        {
                            "user_id": user["id"],
                            "full_name": user["fullName"],
                            "email": user["email"],
                            "server": self.server,
                            "site_id": self.site_id,
                        }
                    )

                if total_returned >= total_available or testing == True:
                    done = True

            return users

        except Exception as e:
            print(f"Error: {e}")
            return response.json()


def make_entry(table_name, resource_data):
    # Prepares SQL insert payload
    columns = resource_data[0].keys()
    column_datatypes = [(col.upper(), "VARCHAR") for col in columns]
    data_rows = [tuple(row.values()) for row in resource_data]

    table = f"YOUR_DATABASE.YOUR_SCHEMA.{table_name}"
    specs = [f"{name} {dtype}" for name, dtype in column_datatypes]
    column_names = [name for name in columns]
    placeholders = ", ".join(["%s"] * len(columns))
    column_list = ", ".join(column_names)
    insert_sql = f"INSERT INTO {table} ({column_list}) VALUES ({placeholders})"

    return {
        "table": table,
        "specs": specs,
        "data": data_rows,
        "insert_sql": insert_sql,
    }
