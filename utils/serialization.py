import json

class DocumentJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        return super().default(obj)
