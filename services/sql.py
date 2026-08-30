import pyodbc
import pandas as pd

from config.settings import SQL


def build_conn_str():
    return (
        f"DRIVER={{{SQL['driver']}}};"
        f"SERVER={SQL['server']};"
        f"DATABASE={SQL['database']};"
        f"Trusted_Connection={SQL.get('trusted_connection', 'yes')};"
        f"Encrypt={SQL.get('encrypt', 'no')};"
        f"TrustServerCertificate={SQL.get('trust_server_certificate', 'yes')};"
        f"Connection Timeout={SQL.get('connect_timeout', 30)};"
    )


def get_assignments():

    sql = """
    SELECT *
    FROM [silver].[vw_MyAssignmentsV2]

    """

    with pyodbc.connect(build_conn_str()) as conn:
        return pd.read_sql(sql, conn)