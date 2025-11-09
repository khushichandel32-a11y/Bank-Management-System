import mysql.connector
from mysql.connector import Error
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, host="localhost", user="root", passwd="Thakur21", database="bank"):
        self.host = host
        self.user = user
        self.passwd = passwd
        self.database = database
        self.connection = None
        self.cursor = None
    
    def connect(self):
        try:
            self.connection = mysql.connector.connect(host=self.host, user=self.user, passwd=self.passwd, database=self.database)
            self.cursor = self.connection.cursor()
            logger.info("Connected to MySQL database")
            return True
        except Error as err:
            logger.error(f"Database error: {err}")
            return False
    
    def disconnect(self):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")
    
    def execute_query(self, query, values=None):
        try:
            if values:
                self.cursor.execute(query, values)
            else:
                self.cursor.execute(query)
            return self.cursor.fetchall()
        except Error as err:
            logger.error(f"Query error: {err}")
            return None
    
    def execute_update(self, query, values=None):
        try:
            if values:
                self.cursor.execute(query, values)
            else:
                self.cursor.execute(query)
            self.connection.commit()
            logger.info(f"Query executed. Rows: {self.cursor.rowcount}")
            return True
        except Error as err:
            self.connection.rollback()
            logger.error(f"Update error: {err}")
            return False
    
    def get_one_result(self, query, values=None):
        try:
            if values:
                self.cursor.execute(query, values)
            else:
                self.cursor.execute(query)
            return self.cursor.fetchone()
        except Error as err:
            logger.error(f"Fetch error: {err}")
            return None
    
    def close_connection(self):
        if self.cursor:
            self.cursor.close()
        if self.connection and self.connection.is_connected():
            self.connection.close()
            logger.info("Connection closed")
