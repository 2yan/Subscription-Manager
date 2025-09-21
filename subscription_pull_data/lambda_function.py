import snow
import json
import logging

from utils import TableauSession, make_entry

logger = logging.getLogger()
logger.setLevel("INFO")


def lambda_handler(event, context):

    try:

        logger.info("Signing in to the Tableau server")

        session = TableauSession()

        logger.info("Getting data from Tableau server")

        group_data = session.get_server_groups()
        schedule_data = session.get_schedules()
        site_data = session.get_all_sites()
        subscription_data = session.get_server_subscriptions_names()
        view_data = session.get_server_views()
        workbook_data = session.get_server_workbooks()
        user_data = session.get_site_users()

        session.sign_out()

        logger.info("Obtained all the data from Tableau REST API and signed out")

        snow_data = {
            "groups": make_entry("groups", group_data),
            "schedules": make_entry("schedules", schedule_data),
            "sites": make_entry("sites", site_data),
            "subscriptions": make_entry("subscriptions", subscription_data),
            "views": make_entry("views", view_data),
            "workbooks": make_entry("workbooks", workbook_data),
            "users": make_entry("users", user_data),
        }

        conn = snow.get_engine(role="YOUR_DATABASE_ROLE")
        cursor = conn.cursor()

        logger.info("Connected to Snowflake, inserting data")

        cursor.execute("USE WAREHOUSE YOUR_WAREHOUSE")

        for key in snow_data:

            snow.delete_table(snow_data[key]["table"], role="YOUR_DATABASE_ROLE")
            snow.create_table(
                snow_data[key]["table"],
                specs=snow_data[key]["specs"],
                role="YOUR_DATABASE_ROLE",
            )

            logger.info(f"{snow_data[key]['table']} recreated")

            cursor.executemany(snow_data[key]["insert_sql"], snow_data[key]["data"])

            logger.info(f"Data pushed to {key} table")

    except Exception as e:

        return {
            "statusCode": 400,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "POST, OPTIONS, GET",
                "Access-Control-Allow-Headers": "Content-Type,Authorization",
            },
            "body": json.dumps(f"Error: {e}"),
        }

    finally:
        if conn:
            cursor.close()
            conn.close()
            logger.info("Connection closed")

    return {
        "statusCode": 200,
        "headers": {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "POST, OPTIONS, GET",
            "Access-Control-Allow-Headers": "Content-Type,Authorization",
        },
        "body": json.dumps("Tables have been updated in the database"),
    }
