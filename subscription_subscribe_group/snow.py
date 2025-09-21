import snowflake.connector
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization
import boto3
import json


def get_creds():
    client = boto3.client("secretsmanager", region_name="us-west-2")
    secret = client.get_secret_value(SecretId="YOUR_SNOWFLAKE_SECRET_NAME")["SecretString"]
    return json.loads(secret)


def get_engine(role):
    creds = get_creds()
    """Creates and returns a Snowflake database connection engine."""
    rsa_key = creds["rsa"]
    password = creds["password"].encode()

    p_key = serialization.load_pem_private_key(
        rsa_key.encode(), password=password, backend=default_backend()
    )

    pkb = p_key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )

    return snowflake.connector.connect(
        user=creds["username"],
        account=creds["account"],
        role=role,
        private_key=pkb,
    )


def do_sql(query, role, warehouse):
    ctx = get_engine(role)

    cur = ctx.cursor()
    cur.execute(f'USE WAREHOUSE "{warehouse}"')
    cur.execute(query)
    cur.close()

    ctx.close()
    return


def create_table(table_name, specs, role):
    table_name = table_name.upper()
    specs = [x.upper() for x in specs]

    query = f"""
    CREATE TABLE IF NOT EXISTS {table_name} (
        {','.join(specs)} );
    """

    do_sql(query, role, warehouse=creds.get("warehouse", "YOUR_WAREHOUSE"))

    return


def delete_table(table_name, role):
    query = f"""
    DROP TABLE IF EXISTS {table_name}
    """
    try:
        do_sql(query, role, warehouse=creds.get("warehouse", "YOUR_WAREHOUSE"))
    except Exception:
        pass
    return 