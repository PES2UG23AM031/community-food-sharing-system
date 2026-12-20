import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def connect_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASS", ""),
        database=os.getenv("DB_NAME", "CommunityFoodSharing"),
        auth_plugin=os.getenv("DB_AUTH_PLUGIN", "mysql_native_password"),
    )
