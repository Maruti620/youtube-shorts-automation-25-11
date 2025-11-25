import gspread
from google.oauth2.service_account import Credentials
import os
from dotenv import load_dotenv

def setup_sample_data():
    """Setup sample data in your Google Sheet"""
    load_dotenv()
    
    sheet_url = os.getenv('GOOGLE_SHEETS_URL')
    if not sheet_url:
        print("❌ GOOGLE_SHEETS_URL not found in .env file")
        return False
    
    if not os.path.exists("credentials.json"):
        print("❌ credentials.json not found")
        return False
    
    try:
        # Authenticate
        scope = ['https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive']
        creds = Credentials.from_service_account_file("credentials.json", scopes=scope)
        client = gspread.authorize(creds)
        
        # Open the sheet
        sheet = client.open_by_url(sheet_url)
        worksheet = sheet.sheet1
        
        # Sample data
        headers = [
            "ID", "Language", "SourceType", "Text/API_Name", "API_Params",
            "ImageURLs", "Voice", "MusicPreference", "DurationSec", "Status",
            "UsedByAPI", "OutputFile", "Notes", "Title", "Description",
            "TagsCSV", "HashtagsCSV", "ThumbnailPath"
        ]
        
        sample_data = [
            ["001", "en", "api", "", "", "", "", "", "25", "PENDING", "", "", "", "", "", "", "", ""],
            ["002", "en", "sheet", "The only way to do great work is to love what you do.", "Steve Jobs", "", "", "", "30", "PENDING", "", "", "", "", "", "", "", ""],
            ["003", "hi", "sheet", "जीवन में सफलता पाने के लिए, आपको अपने सपनों का पीछा करना होगा", "अज्ञात", "", "", "", "28", "PENDING", "", "", "", "", "", "", "", ""],
            ["004", "kn", "sheet", "ಜೀवನವು ನಮಗೆ ನೀಡುವ ಅತ್ಯುತ್ತಮ ವಸ್ತುಗಳು ಉತ್ತಮ ಸ್ನೇಹಿತರು", "ಸ್ವಾಮಿ ವಿವೇಕಾನಂದ", "", "", "", "26", "PENDING", "", "", "", "", "", "", "", ""],
            ["005", "te", "sheet", "మీ జీవితంలో మీరు ఏమి కోరుకుంటున్నారో దాని కోసం పని చేయండి", "అజ్ఞాత", "", "", "", "27", "PENDING", "", "", "", "", "", "", "", ""],
            ["006", "en", "api", "", "", "", "", "", "22", "PENDING", "", "", "", "", "", "", "", ""],
            ["007", "hi", "sheet", "समय सबसे valuable चीज है जिसे आप खर्च कर सकते हैं", "अरस्तू", "", "", "", "29", "PENDING", "", "", "", "", "", "", "", ""],
            ["008", "en", "sheet", "Don't watch the clock; do what it does. Keep going.", "Sam Levenson", "", "", "", "24", "PENDING", "", "", "", "", "", "", "", ""],
            ["009", "kn", "sheet", "ನೀವು ನಿಮ್ಮ ಕನಸುಗಳನ್ನು ನಂಬಿದರೆ, ಅವು ನಿಜವಾಗಬಹುದು", "ಡಾ. ಎ.ಪಿ.ಜೆ. ಅಬ್ದುಲ್ ಕಲಾಂ", "", "", "", "31", "PENDING", "", "", "", "", "", "", "", ""],
            ["010", "te", "sheet", "సాఫల్యం సాధించడానికి మీరు మీ లక్ష్యాలపై దృష్టి పెట్టాలి", "అజ్ఞాత", "", "", "", "25", "PENDING", "", "", "", "", "", "", "", ""]
        ]
        
        # Clear existing data and add new data
        worksheet.clear()
        worksheet.update('A1', [headers])
        worksheet.update('A2', sample_data)
        
        print("✅ Sample data added successfully!")
        print(f"📊 Total tasks: {len(sample_data)}")
        print("🌐 Languages: English, Hindi, Kannada, Telugu")
        print("📝 Source Types: API (5), Custom (5)")
        print("\n🚀 Run: python main.py to process these tasks!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n🔧 Troubleshooting:")
        print("1. Check if credentials.json exists")
        print("2. Verify GOOGLE_SHEETS_URL in .env")
        print("3. Ensure sheet is shared with service account")
        return False

if __name__ == "__main__":
    print("🚀 Setting up sample data in Google Sheets...")
    setup_sample_data()