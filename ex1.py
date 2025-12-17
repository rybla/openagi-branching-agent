import subprocess
import os
from dotenv import load_dotenv

load_dotenv()

command = [
    "oagi",
    "agent",
    "run",
    '"Use Google to search for \"cute dogs\"',
    "--model",
    '"lux-thinker-1"',
]
result = subprocess.run(command, capture_output=True, text=True, check=False, env=os.environ)
output = result.stdout

print(f"output: {output}")
