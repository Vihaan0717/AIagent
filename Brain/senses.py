import psutil
import GPUtil
import platform
from datetime import datetime

class BodySense:
    def __init__(self):
        self.os = platform.system()
        
    def get_vitals(self):
        # 1. CPU
        cpu = psutil.cpu_percent(interval=0.5)
        # 2. RAM
        ram = psutil.virtual_memory().percent
        # 3. GPU (ASUS TUF)
        gpu_stats = []
        try:
            gpus = GPUtil.getGPUs()
            for gpu in gpus:
                gpu_stats.append(f"{gpu.name}: {gpu.load*100}% | {gpu.temperature}C")
        except:
            gpu_stats = ["No GPU Data"]

        return {
            "timestamp": datetime.now().isoformat(),
            "cpu": f"{cpu}%",
            "ram": f"{ram}%",
            "gpu": gpu_stats
        }