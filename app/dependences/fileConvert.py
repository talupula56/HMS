###########################################################################################################################
###########################################################################################################################
###########################################################################################################################




import os
import uuid
import re
import shutil
import aiofiles
import platform
import time
from dotenv import load_dotenv


if platform.system() == "Windows":
    load_dotenv("Windows.env")
elif platform.system() == "Linux":
    load_dotenv("Linux.env")


###############
## function to create a unique temporary folder
def create_temp_folder():
    """Create a unique temporary folder for an execution"""
    try:
        temp_dir = os.getenv("TempDir")
        folder_name = os.path.join(temp_dir, f"temp_{uuid.uuid4()}")
        os.makedirs(folder_name, exist_ok=True)
        return folder_name
    except Exception as e:
        raise Exception(f"Error creating temporary folder: {e}")

###############
## function to extract Java class name
def get_java_class_name(code):
    """Extract the first class name from Java code (public or non-public)"""
    match = re.search(r'class\s+(\w+)', code)
    if match:
        class_name = match.group(1)
        if re.match(r'^[a-zA-Z_$][a-zA-Z\d_$]*$', class_name):
            return class_name
    return None

###############
## function to create the file according to language specified
async def string_to_file(input, language):
    """Function to convert the STRING into FILE"""
    try:
        ## mention the extensions here
        extensions = {
            "python": "py",
            "java": "java",
            "php": "php",
            "NodeJs":"js",
            "inputs": "in"
        }
        extension = extensions.get(language)
        if not extension:
            raise ValueError(f"Unsupported language: {language}")

        ## create a unique temporary folder
        folder_name = create_temp_folder()
        
        ## determine file name
        if language == "java":
            class_name = get_java_class_name(input) or "main"
            file_name = os.path.join(folder_name, f"{class_name}.{extension}")
        elif language == "python":
            file_name = os.path.join(folder_name, f"main.{extension}")
        elif language == "php":
            file_name = os.path.join(folder_name, f"main.{extension}")
        elif language == "NodeJs":
            file_name = os.path.join(folder_name, f"main.{extension}")
        else:
            file_name = os.path.join(folder_name, f"input.{extension}")

        async with aiofiles.open(file_name, 'w') as f:
            await f.write(input)

    
        ## return both folder and file name for cleanup and execution
        return folder_name, file_name
    
    except Exception as e:
        raise Exception(f"Error writing file: {e}")

def remove_file(folder_name):
    """Remove the mentioned folder and all its contents"""
    try:
        if os.path.exists(folder_name):
            shutil.rmtree(folder_name)
    except Exception as e:
        raise Exception(f"Error removing folder: {e}")







