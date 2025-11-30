import psycopg2

def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="obistudents",
        user="postgres",
        password="Obi12345",
        port="5432"
    )

