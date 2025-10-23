from utilities import get_env_var, log
import requests

def add_assignment_to_notion(title, due_date, course):
    url = "https://api.notion.com/v1/pages"
    headers = {
        "Authorization": f"Bearer {get_env_var('NOTION_TOKEN')}",
        "Notion-Version": "2022-06-28",
        "Content-Type": "application/json"
    }

    data = {
        "parent": {"database_id": get_env_var("NOTION_DATABASE_ID")},
        "properties": {
            "Task": {"title": [{"text": {"content": title}}]},
            "Due": {"date": {"start": due_date}},
            "Class": { "select": { "name": course } },
        }
    }

    res = requests.post(url, headers=headers, json=data)
    if res.status_code == 200:
        log(f"Added: {title}", "SUCCESS")
    else:
        log(f"Failed to add {title}: {res.status_code}", "ERROR")
        print(res.text)
