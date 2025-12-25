import yaml

def load_prompt(prompt_path, version, name):
    """
    Loads a specific version of a prompt from a YAML file.
    """
    with open(prompt_path, 'r') as f:
        prompts = yaml.safe_load(f)
    return prompts[name][version]