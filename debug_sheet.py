import gspread
from google.oauth2.service_account import Credentials
import os
from dotenv import load_dotenv

def debug_sheet():
    load_dotenv()
    
    sheet_url = os.getenv('GOOGLE_SHEETS_URL')
    print(f"🔗 Sheet URL: {sheet_url}")
    
    if not os.path.exists("credentials.json"):
        print("❌ credentials.json not found")
        return
    
    try:
        # Authenticate
        scope = ['https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive']
        creds = Credentials.from_service_account_file("credentials.json", scopes=scope)
        client = gspread.authorize(creds)
        
        # Open sheet
        sheet = client.open_by_url(sheet_url)
        worksheet = sheet.sheet1
        
        # Get all data
        all_data = worksheet.get_all_records()
        print(f"📊 Total rows found: {len(all_data)}")
        
        if not all_data:
            print("❌ No data found in sheet")
            return
        
        # Show headers
        headers = worksheet.row_values(1)
        print(f"📋 Headers: {headers}")
        
        # Show first few rows
        print("\n🔍 First 3 rows of data:")
        for i, row in enumerate(all_data[:3], 1):
            print(f"Row {i+1}: {row}")
        
        # Check for PENDING status
        pending_tasks = [row for row in all_data if row.get('Status', '').upper() == 'PENDING']
        print(f"\n🎯 PENDING tasks found: {len(pending_tasks)}")
        
        if pending_tasks:
            for task in pending_tasks:
                print(f"  - ID: {task.get('ID', 'N/A')}, Text: {task.get('Text/API_Name', 'N/A')[:30]}...")
        else:
            print("❌ No tasks with Status='PENDING' found")
            print("💡 Make sure you use exact spelling: PENDING (all caps)")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🔧 Debugging Google Sheet...")
    debug_sheet()