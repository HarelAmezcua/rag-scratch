import yaml
from pathlib import Path

ROOT_PATH = Path(__file__).resolve().parent

def get_configs () -> dict | None:
    yaml_config_path = ROOT_PATH / "config.yaml"
    try :
        with open(yaml_config_path, 'r') as file:
            configs = yaml.safe_load(file)
            return configs
    except Exception as e:
        print(e)
        return None


configs = get_configs()