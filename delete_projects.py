from dotenv import load_dotenv
from langsmith import Client

load_dotenv()
client = Client()

to_delete = [
    "langsmith-deployment"
]

for name in to_delete:
    client.delete_project(project_name=name)
    print("Deleted:", name)