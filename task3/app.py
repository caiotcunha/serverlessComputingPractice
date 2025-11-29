import os
import redis
import json
from datetime import datetime, timezone, timedelta
import time
import importlib
import zipfile

REDIS_HOST = os.getenv("DATABASE_URL", "192.168.121.171")
REDIS_PORT = os.getenv("REDIS_PORT", "6379")
REDIS_INPUT_KEY = os.getenv("REDIS_INPUT_KEY", "metrics")
REDIS_OUTPUT_KEY = os.getenv("REDIS_OUTPUT_KEY", "2020006434-proj3-output")
REDIS_MONITORING_PERIOD = int(os.getenv("REDIS_MONITORING_PERIOD", 5))
PATH_OPT = "/opt"
PATH_USER_MODULE = "/opt/usermodule.py"
PATH_ZIP_FILE = "/opt/zipfile.zip"
FUNCTION_HANDLER = os.getenv("FUNCTION_HANDLER", 'handler1')

def extractZipFile():
    zip_file_path = os.path.expanduser(PATH_ZIP_FILE)

    if not os.path.exists(zip_file_path):
        raise FileNotFoundError(f"Zip file not found at {zip_file_path}")

    extract_to = os.path.dirname(zip_file_path)

    with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)
        print(f"Extracted {zip_file_path} to {extract_to}")

def getHandler():
    opt_dir = os.path.expanduser(PATH_OPT)

    if not os.path.exists(opt_dir) or not os.path.isdir(opt_dir):
        raise FileNotFoundError(f"The directory {opt_dir} does not exist or is not a directory.")

    for file_name in os.listdir(opt_dir):
        if file_name.endswith(".py"):
            file_path = os.path.join(opt_dir, file_name)

            spec = importlib.util.spec_from_file_location(file_name[:-3], file_path)
            module = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(module)
            except Exception as e:
                continue

            if hasattr(module, FUNCTION_HANDLER):
                return getattr(module, FUNCTION_HANDLER)

    raise ImportError(f"No function named {FUNCTION_HANDLER} found in any Python file under {opt_dir}.")


extractZipFile()
handler = getHandler()

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)

class Context:
    def __init__(self, host, port, input_key, output_key, function_getmtime, last_execution, env ):
        self.host = host
        self.port = port
        self.input_key = input_key
        self.output_key = output_key
        self.function_getmtime = function_getmtime
        self.last_execution = last_execution
        self.env = env

get_time = datetime.now().isoformat()  
last_execution = datetime.now().isoformat()

context = Context(REDIS_HOST, REDIS_PORT, REDIS_INPUT_KEY, REDIS_OUTPUT_KEY, get_time, last_execution, {})

lastInptStr = ''

while True:
    last_execution = datetime.now().isoformat()
    currentInptStr = r.get(REDIS_INPUT_KEY).decode('utf-8')
    inpt = json.loads(currentInptStr)

    if lastInptStr != currentInptStr:
        userEnv = context.env
        context = Context(REDIS_HOST, REDIS_PORT, REDIS_INPUT_KEY, REDIS_OUTPUT_KEY, get_time, last_execution, userEnv)

        outpt = handler(inpt, context)
        outptByteStr = json.dumps(outpt).encode('utf-8')

        r.set(REDIS_OUTPUT_KEY, outptByteStr )
    
    lastInptStr = currentInptStr
    time.sleep(REDIS_MONITORING_PERIOD)
