import os
from dotenv import load_dotenv
load_dotenv(".env.example") 
spark_app_id=os.getenv("APP_ID")
print(spark_app_id)