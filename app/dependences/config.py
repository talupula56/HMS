import json
import platform
import os
from dotenv import load_dotenv

if platform.system() == "Windows":
    load_dotenv("Windows.env")
if platform.system() == "Linux":
    load_dotenv("Linux.env")
# Cache compilerQuestions.json at startup
global_test_cases = {}
QuestionsPath = os.getenv("QuestionsPath")
try:
    with open(QuestionsPath, 'r') as file:
        global_test_cases = json.load(file)
except Exception as e:
    print(f"Error loading compilerQuestions.json: {e}")