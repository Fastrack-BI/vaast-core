class IngestorRegistry:
    def __init__(self):
        self._ingestors: dict[str, type] = {}

    def register(self, ingestor_class):
        self._ingestors[ingestor_class.slug] = ingestor_class

    def get(self, slug):
        return self._ingestors.get(slug)

    def all(self):
        return list(self._ingestors.values())


ingestor_registry = IngestorRegistry()
