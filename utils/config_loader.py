# import yaml


# def load_config(config_path: str = "config/config.yaml") -> dict:
#     with open(config_path, "r") as file:
#         config=yaml.safe_load(file)
#     return config

# utils/config_loader.py
from pathlib import Path
import yaml
import os

def load_config(config_path: str = None) -> dict:
    """
    Loads a YAML configuration file.
    
    Args:
        config_path (str, optional): The path to the config file. 
                                     If None, it defaults to the 'config' directory 
                                     at the project's root.
    Returns:
        dict: The loaded configuration.
    """
    if config_path is None:
        # Get the path of the current script file (config_loader.py)
        script_dir = Path(__file__).parent
        
        # Navigate up one level to the project root and then down into the config directory
        project_root = script_dir.parent
        config_path = project_root / "config" / "config.yaml"

    try:
        with open(config_path, "r") as file:
            config = yaml.safe_load(file)
        return config
    except FileNotFoundError as e:
        raise FileNotFoundError(
            f"Config file not found at: {config_path}. Please check your project structure."
        ) from e