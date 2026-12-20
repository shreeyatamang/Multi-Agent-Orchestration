import chromadb
from app import memory


def use_temp_memory(tmp_path, monkeypatch):
    client = chromadb.PersistentClient(path=str(tmp_path))
    monkeypatch.setattr(memory, "reports", client.get_or_create_collection("test_reports"))


def test_save_and_find(tmp_path, monkeypatch):
    use_temp_memory(tmp_path, monkeypatch)
    memory.save_report("solar in Nepal", "Nepal has great solar potential.")
    assert memory.find_similar("solar energy") != []


def test_unrelated_topic_returns_nothing(tmp_path, monkeypatch):
    use_temp_memory(tmp_path, monkeypatch)
    memory.save_report("solar in Nepal", "Nepal has great solar potential.")
    assert memory.find_similar("chocolate cake recipe") == []