import gspread
from google.oauth2.service_account import Credentials
import os
from dotenv import load_dotenv

def test_fixed_sheets():
    load_dotenv()
    
    sheet_url = os.getenv('GOOGLE_SHEETS_URL')
    print("🧪 Testing Fixed Sheets Integration...")
    
    try:
        # Authenticate
        scope = ['https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive']
        creds = Credentials.from_service_account_file("credentials.json", scopes=scope)
        client = gspread.authorize(creds)
        
        # Open sheet - using sheet1 (first worksheet)
        spreadsheet = client.open_by_url(sheet_url)
        sheet = spreadsheet.sheet1
        
        print(f"✅ Successfully accessed first worksheet: '{sheet.title}'")
        
        # Get all data
        records = sheet.get_all_records()
        print(f"📊 Total rows: {len(records)}")
        
        # Check pending tasks
        pending_tasks = [row for row in records if row.get('Status') == 'PENDING']
        print(f"🎯 PENDING tasks found: {len(pending_tasks)}")
        
        if pending_tasks:
            print("\n📝 First 3 pending tasks:")
            for task in pending_tasks[:3]:
                print(f"   - ID: {task.get('ID')}, Language: {task.get('Language')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = test_fixed_sheets()
    if success:
        print("\n🎉 Sheet access working! Now run: python main.py")
    else:
        print("\n❌ Still having issues. Let's try the nuclear option...")