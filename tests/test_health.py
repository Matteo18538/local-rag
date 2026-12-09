from types import SimpleNamespace

from rag.health import check_setup


class FakeClient:
    def __init__(self, models=None, offline=False):
        self.models = models or []
        self.offline = offline

    def list(self):
        if self.offline:
            raise ConnectionError("Failed to connect to Ollama")
        return SimpleNamespace(models=[SimpleNamespace(model=m) for m in self.models])


def test_alles_installiert():
    client = FakeClient(["bge-m3:latest", "qwen3:8b"])
    assert check_setup(client, ["bge-m3", "qwen3:8b"]) == []


def test_ollama_nicht_erreichbar():
    problems = check_setup(FakeClient(offline=True), ["bge-m3"])
    assert len(problems) == 1
    assert "nicht erreichbar" in problems[0]


def test_fehlendes_modell_nennt_pull_befehl():
    problems = check_setup(FakeClient(["bge-m3:latest"]), ["bge-m3", "gemma3:12b"])
    assert problems == ["Modell 'gemma3:12b' ist nicht installiert. Herunterladen mit: ollama pull gemma3:12b"]


def test_doppelte_modelle_nur_einmal_gemeldet():
    assert len(check_setup(FakeClient([]), ["qwen3:8b", "qwen3:8b"])) == 1
