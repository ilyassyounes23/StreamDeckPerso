import collections
import time
import warnings
import winreg
import psutil
from companion.config import load_config, save_config

# Ignorer le avertissement de dépréciation pynvml vs nvidia-ml-py au démarrage
warnings.filterwarnings("ignore", category=FutureWarning)

HAS_NVML = False
try:
    import pynvml
    pynvml.nvmlInit()
    HAS_NVML = True
except Exception:
    HAS_NVML = False

HAS_PDH = False
try:
    import win32pdh
    HAS_PDH = True
except Exception:
    HAS_PDH = False


class HardwareMonitor:
    """
    Moniteur matériel universel Windows :
    - CPU : nom dynamique via registre + charge psutil
    - GPU dédié : NVIDIA via NVML (charge, VRAM, température), sinon AMD/autre via registre + compteurs PDH Windows
    - GPU intégré : nom dynamique via registre + charge réelle Windows Engine 3D (indépendant de la langue Windows)
    """

    def __init__(self, history_len=30):
        self.history_len = history_len
        self.cpu_history = collections.deque(maxlen=history_len)
        self.gpu_dedicated_history = collections.deque(maxlen=history_len)
        self.gpu_integrated_history = collections.deque(maxlen=history_len)
        self.ram_history = collections.deque(maxlen=history_len)

        self.cpu_name = self._detect_cpu_name()
        reg_gpus = self._detect_registry_gpus()

        # Identifier les cartes graphiques installées dynamiquement sans nom codé en dur
        intel_gpus = [g for g in reg_gpus if "intel" in g.lower()]
        discrete_gpus = [g for g in reg_gpus if any(k in g.lower() for k in ["nvidia", "amd", "radeon", "geforce", "rtx", "gtx", "rx "])]

        self.nvml_handle = None
        self.dedicated_gpu_name = discrete_gpus[0] if discrete_gpus else (reg_gpus[0] if reg_gpus else "GPU Dédié")
        self.integrated_gpu_name = intel_gpus[0] if intel_gpus else (reg_gpus[0] if reg_gpus else "GPU Intégré")
        self._init_nvidia()

        # Requête PDH persistante (AddEnglishCounter fonctionne sur Windows FR, EN, ES, DE, etc.)
        self._pdh_query = None
        self._pdh_gpu_counter = None
        self._last_pdh_val = 0.0
        self._init_pdh_gpu()

        self.preferred_gpu = load_config().get("preferred_gpu", "dedicated")
        psutil.cpu_percent(interval=None)

    def _detect_cpu_name(self):
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
                val, _ = winreg.QueryValueEx(k, "ProcessorNameString")
                return " ".join(val.strip().split())
        except Exception:
            return "Processeur Windows"

    def _detect_registry_gpus(self):
        gpus = []
        base = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base) as k:
                for i in range(16):
                    try:
                        sub = winreg.EnumKey(k, i)
                        if sub.isdigit():
                            with winreg.OpenKey(k, sub) as sk:
                                desc, _ = winreg.QueryValueEx(sk, "DriverDesc")
                                if desc and desc not in gpus:
                                    gpus.append(desc.strip())
                    except OSError:
                        continue
        except Exception:
            pass
        return gpus

    def _init_nvidia(self):
        if HAS_NVML:
            try:
                cnt = pynvml.nvmlDeviceGetCount()
                if cnt > 0:
                    self.nvml_handle = pynvml.nvmlDeviceGetHandleByIndex(0)
                    name = pynvml.nvmlDeviceGetName(self.nvml_handle)
                    if isinstance(name, bytes):
                        name = name.decode("utf-8")
                    self.dedicated_gpu_name = name
            except Exception:
                self.nvml_handle = None

    def _init_pdh_gpu(self):
        if not HAS_PDH:
            return
        try:
            self._pdh_query = win32pdh.OpenQuery()
            self._pdh_gpu_counter = win32pdh.AddEnglishCounter(
                self._pdh_query,
                r"\GPU Engine(*engtype_3D)\Utilization Percentage"
            )
            win32pdh.CollectQueryData(self._pdh_query)
        except Exception:
            self._pdh_query = None
            self._pdh_gpu_counter = None

    def _sample_pdh_gpu(self):
        if not self._pdh_query or not self._pdh_gpu_counter:
            return None
        try:
            win32pdh.CollectQueryData(self._pdh_query)
            vals = win32pdh.GetFormattedCounterArray(self._pdh_gpu_counter, win32pdh.PDH_FMT_DOUBLE)
            if isinstance(vals, dict) and vals:
                total = min(100.0, max(0.0, sum(vals.values())))
                self._last_pdh_val = round(total, 1)
            return self._last_pdh_val
        except Exception:
            return self._last_pdh_val

    def get_cpu_stats(self):
        try:
            val = round(psutil.cpu_percent(interval=None), 1)
            val = max(0.0, min(100.0, val))
            self.cpu_history.append(val)
            return {
                "name": self.cpu_name,
                "percent": val,
                "cores": psutil.cpu_count(logical=False) or 4,
                "threads": psutil.cpu_count(logical=True) or 8,
                "history": list(self.cpu_history),
                "available": True
            }
        except Exception as e:
            return {
                "name": self.cpu_name,
                "percent": 0.0,
                "history": list(self.cpu_history),
                "available": False,
                "error": str(e)
            }

    def get_gpu_dedicated_stats(self):
        if HAS_NVML and self.nvml_handle:
            try:
                util = pynvml.nvmlDeviceGetUtilizationRates(self.nvml_handle)
                mem = pynvml.nvmlDeviceGetMemoryInfo(self.nvml_handle)
                temp = 0
                try:
                    temp = pynvml.nvmlDeviceGetTemperature(self.nvml_handle, pynvml.NVML_TEMPERATURE_GPU)
                except Exception:
                    pass

                val = max(0.0, min(100.0, round(float(util.gpu), 1)))
                self.gpu_dedicated_history.append(val)
                return {
                    "id": "dedicated",
                    "name": self.dedicated_gpu_name,
                    "percent": val,
                    "vram_used_mb": int(mem.used // (1024 * 1024)),
                    "vram_total_mb": int(mem.total // (1024 * 1024)),
                    "temp_c": temp,
                    "history": list(self.gpu_dedicated_history),
                    "available": True,
                    "status_label": "Actif"
                }
            except Exception:
                pass

        # Fallback générique (AMD Radeon ou GPU sans NVML) via compteurs Windows PDH
        pdh_val = self._sample_pdh_gpu()
        if pdh_val is not None:
            self.gpu_dedicated_history.append(pdh_val)
            return {
                "id": "dedicated",
                "name": self.dedicated_gpu_name,
                "percent": pdh_val,
                "history": list(self.gpu_dedicated_history),
                "available": True,
                "status_label": "Windows GPU"
            }

        return {
            "id": "dedicated",
            "name": self.dedicated_gpu_name,
            "percent": 0.0,
            "history": list(self.gpu_dedicated_history),
            "available": False,
            "status_label": "Non détectée"
        }

    def get_gpu_integrated_stats(self):
        pdh_val = self._sample_pdh_gpu()
        val = pdh_val if pdh_val is not None else 0.0
        self.gpu_integrated_history.append(val)
        return {
            "id": "integrated",
            "name": self.integrated_gpu_name,
            "percent": val,
            "history": list(self.gpu_integrated_history),
            "available": True,
            "status_label": "GPU Intégré"
        }

    def get_ram_stats(self):
        try:
            v = psutil.virtual_memory()
            val = round(v.percent, 1)
            self.ram_history.append(val)
            return {
                "percent": val,
                "used_gb": round(v.used / (1024**3), 1),
                "total_gb": round(v.total / (1024**3), 1),
                "available": True
            }
        except Exception:
            return {"percent": 0.0, "available": False}

    def get_full_snapshot(self):
        cpu = self.get_cpu_stats()
        dedicated = self.get_gpu_dedicated_stats()
        integrated = self.get_gpu_integrated_stats()
        ram = self.get_ram_stats()

        cfg = load_config()
        pref = cfg.get("preferred_gpu", "dedicated")
        active_gpu = dedicated if (pref == "dedicated" and dedicated.get("available")) else integrated

        return {
            "cpu": cpu,
            "gpu_active": active_gpu,
            "gpus": [dedicated, integrated],
            "preferred_gpu": pref,
            "ram": ram,
            "timestamp": time.time()
        }

    def set_preferred_gpu(self, gpu_id: str):
        if gpu_id in ["dedicated", "integrated"]:
            cfg = load_config()
            cfg["preferred_gpu"] = gpu_id
            save_config(cfg)
            self.preferred_gpu = gpu_id
            return True
        return False
