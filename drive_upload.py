from pydrive2.auth import GoogleAuth
from pydrive2.drive import GoogleDrive
import os

def upload_to_drive(file_path):
    """Authenticates and uploads a file to the root of Google Drive."""
    try:
        # 1. Authentication
        gauth = GoogleAuth()
        # Look for saved credentials or open browser for first-time login
        gauth.LocalWebserverAuth()
        drive = GoogleDrive(gauth)

        # 2. Check if file exists
        if not os.path.exists(file_path):
            print(f"Error: {file_path} not found.")
            return

        # 3. Create and Upload
        print(f"Uploading {file_path} to Google Drive...")
        file_drive = drive.CreateFile({'title': os.path.basename(file_path)})
        file_drive.SetContentFile(file_path)
        file_drive.Upload()

        print(f"Successfully uploaded! File ID: {file_drive['id']}")
    except Exception as e:
        print(f"Upload failed: {e}")


"""from pydrive2.auth import GoogleAuth
from pydrive2.drive import GoogleDrive
import os

def upload_to_drive(file_path):
    try:
        gauth = GoogleAuth()
        gauth.LocalWebserverAuth()
        drive = GoogleDrive(gauth)

        if not os.path.exists(file_path):
            print(f"Error: {file_path} not found.")
            return

        file_drive = drive.CreateFile({'title': os.path.basename(file_path)})
        file_drive.SetContentFile(file_path)
        file_drive.Upload()

        print(f"Successfully uploaded '{file_path}' to Google Drive!")
    except Exception as e:
        print(f"An error occurred: {e}")"""


"""from pydrive2.auth import GoogleAuth
from pydrive2.drive import GoogleDrive
import os

def upload_to_drive(file_path):
    try:
        # 1. Authenticate
        gauth = GoogleAuth()
        # This opens a browser window for the first-time login
        gauth.LocalWebserverAuth()
        drive = GoogleDrive(gauth)

        # 2. Check if file exists locally
        if not os.path.exists(file_path):
            print(f"Error: {file_path} not found.")
            return

        # 3. Create and Upload File
        # You can change 'title' to whatever you want the file named on Drive
        file_drive = drive.CreateFile({'title': os.path.basename(file_path)})
        file_drive.SetContentFile(file_path)
        file_drive.Upload()

        print(f"Successfully uploaded '{file_path}' to Google Drive!")
        print(f"File ID: {file_drive['id']}")

    except Exception as e:
        print(f"An error occurred: {e}")

# Run the function
upload_to_drive("unique_detections.csv")"""