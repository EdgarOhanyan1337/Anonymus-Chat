import json
import os
from typing import Dict, Any

class I18n:
    def __init__(self, locales_dir: str = "locales"):
        self.locales: Dict[str, Dict[str, str]] = {}
        self.locales_dir = locales_dir
        self.load_locales()

    def load_locales(self):
        # We need to ensure we use absolute path based on the project root
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        locales_path = os.path.join(base_dir, self.locales_dir)
        
        if not os.path.exists(locales_path):
            return

        for filename in os.listdir(locales_path):
            if filename.endswith(".json"):
                lang = filename.split(".")[0]
                with open(os.path.join(locales_path, filename), "r", encoding="utf-8") as f:
                    self.locales[lang] = json.load(f)

    def t(self, key: str, lang: str = "en", **kwargs: Any) -> str:
        translations = self.locales.get(lang) or self.locales.get("en", {})
        text = translations.get(key, key)
        if kwargs:
            try:
                text = text.format(**kwargs)
            except KeyError:
                pass
        return text

i18n = I18n()
t = i18n.t
