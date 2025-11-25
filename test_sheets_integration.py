import os
from dotenv import load_dotenv
from sheets_helper import SheetsHelper

def test_sheets():
    load_dotenv()
    
    sheet_url = os.getenv('GOOGLE_SHEETS_URL')
    print(f"Sheet URL: {sheet_url}")
    
    try:
        sheets = SheetsHelper()
        tasks = sheets.get_pending_tasks(sheet_url)
        print(f"Found {len(tasks)} pending tasks")
        
        for task in tasks:
            print(f"Task: {task}")
            
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure:")
        print("1. credentials.json exists in project root")
        print("2. Google Sheet is shared with service account")
        print("3. Sheet has the correct header structure")

if __name__ == "__main__":
    test_sheets()