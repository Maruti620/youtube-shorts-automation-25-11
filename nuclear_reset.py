import gspread
from google.oauth2.service_account import Credentials
import os
from dotenv import load_dotenv

def nuclear_reset():
    load_dotenv()
    
    sheet_url = os.getenv('GOOGLE_SHEETS_URL')
    print("🚀 NUCLEAR RESET - Complete Sheet Rebuild")
    
    try:
        # Authenticate
        scope = ['https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive']
        creds = Credentials.from_service_account_file("credentials.json", scopes=scope)
        client = gspread.authorize(creds)
        
        # Open sheet
        spreadsheet = client.open_by_url(sheet_url)
        worksheet = spreadsheet.sheet1
        
        # Clear everything
        worksheet.clear()
        print("✅ Sheet cleared")
        
        # Add headers and sample data
        headers = [
            "ID", "Language", "SourceType", "Text/API_Name", "API_Params",
            "ImageURLs", "Voice", "MusicPreference", "DurationSec", "Status",
            "UsedByAPI", "OutputFile", "Notes", "Title", "Description",
            "TagsCSV", "HashtagsCSV", "ThumbnailPath"
        ]
        
        sample_data = [
            ["001", "en", "api", "", "", "", "", "", "25", "PENDING", "", "", "", "", "", "", "", ""],
            ["002", "en", "sheet", "The only way to do great work is to love what you do.", "Steve Jobs", "", "", "", "30", "PENDING", "", "", "", "", "", "", "", ""],
            ["003", "hi", "sheet", "जीवन में सफलता पाने के लिए आपको अपने सपनों का पीछा करना होगा", "अज्ञात", "", "", "", "28", "PENDING", "", "", "", "", "", "", "", ""],
        ]
        
        worksheet.update('A1', [headers])
        worksheet.update('A2', sample_data)
        
        print("✅ Sample data added")
        print(f"📊 Worksheet name: '{worksheet.title}'")
        print("🎯 All tasks set to PENDING status")
        print("\n🚀 NOW RUN: python main.py")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    nuclear_reset()
    