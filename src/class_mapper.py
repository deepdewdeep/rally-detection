class ClassMapper:
    def __init__(self, model_names=None, yaml_names=None):
        # Prefer model names if available
        self.raw_names = model_names or yaml_names or {}
        self.mapping = {}
        self._normalize()

    def _normalize(self):
        for class_id, name in self.raw_names.items():
            name_lower = name.lower()
            if 'ball' in name_lower:
                self.mapping[class_id] = "BALL_GROUP"
            elif 'racket' in name_lower:
                self.mapping[class_id] = "RACKET_GROUP"
            elif 'person' in name_lower or 'player' in name_lower:
                self.mapping[class_id] = "PERSON_GROUP"
            else:
                self.mapping[class_id] = "OTHER_GROUP"

    def get_group(self, class_id):
        return self.mapping.get(class_id, "UNKNOWN_GROUP")
