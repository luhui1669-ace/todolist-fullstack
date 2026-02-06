from fastapi.testclient import TestClient

from app.main import create_app


def make_client(tmp_path) -> TestClient:
    db_path = tmp_path / "test.db"
    app = create_app(db_path=str(db_path))
    return TestClient(app)


def test_health(tmp_path):
    with make_client(tmp_path) as client:
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json() == {"ok": True}


def test_crud_and_filters(tmp_path):
    with make_client(tmp_path) as client:
        # empty
        r = client.get("/api/todos")
        assert r.status_code == 200
        assert r.json()["items"] == []

        # create
        r = client.post("/api/todos", json={"title": "  A  "})
        assert r.status_code == 201
        todo = r.json()
        assert todo["title"] == "A"
        assert todo["completed"] is False
        todo_id = todo["id"]

        # list all
        r = client.get("/api/todos?filter=all")
        assert r.status_code == 200
        assert len(r.json()["items"]) == 1

        # active filter
        r = client.get("/api/todos?filter=active")
        assert r.status_code == 200
        assert len(r.json()["items"]) == 1

        # complete it
        r = client.patch(f"/api/todos/{todo_id}", json={"completed": True})
        assert r.status_code == 200
        assert r.json()["completed"] is True

        # completed filter
        r = client.get("/api/todos?filter=completed")
        assert r.status_code == 200
        assert len(r.json()["items"]) == 1

        # active filter now empty
        r = client.get("/api/todos?filter=active")
        assert r.status_code == 200
        assert r.json()["items"] == []

        # delete single
        r = client.delete(f"/api/todos/{todo_id}")
        assert r.status_code == 204

        r = client.get("/api/todos")
        assert r.status_code == 200
        assert r.json()["items"] == []


def test_validation_and_bulk_delete(tmp_path):
    with make_client(tmp_path) as client:
        # validation
        r = client.post("/api/todos", json={"title": "   "})
        assert r.status_code == 400
        assert r.json()["detail"] == "title_empty"

        r = client.post("/api/todos", json={"title": "x" * 201})
        assert r.status_code == 400
        assert r.json()["detail"] == "title_too_long"

        # create 3 todos
        a = client.post("/api/todos", json={"title": "a"}).json()
        b = client.post("/api/todos", json={"title": "b"}).json()
        c = client.post("/api/todos", json={"title": "c"}).json()

        # mark two completed
        client.patch(f"/api/todos/{a['id']}", json={"completed": True})
        client.patch(f"/api/todos/{c['id']}", json={"completed": True})

        # bulk delete completed
        r = client.delete("/api/todos?mode=completed")
        assert r.status_code == 200
        assert r.json()["deleted"] == 2

        r = client.get("/api/todos")
        assert len(r.json()["items"]) == 1

        # bulk delete all
        r = client.delete("/api/todos?mode=all")
        assert r.status_code == 200
        assert r.json()["deleted"] == 1

        r = client.get("/api/todos")
        assert r.json()["items"] == []


def test_not_found_cases(tmp_path):
    with make_client(tmp_path) as client:
        # patch non-existent
        r = client.patch("/api/todos/999999", json={"completed": True})
        assert r.status_code == 404
        assert r.json()["detail"] == "todo_not_found"

        # delete non-existent
        r = client.delete("/api/todos/999999")
        assert r.status_code == 404
        assert r.json()["detail"] == "todo_not_found"


def test_query_and_body_validation(tmp_path):
    with make_client(tmp_path) as client:
        # invalid filter -> 422 (Literal validation)
        r = client.get("/api/todos?filter=unknown")
        assert r.status_code == 422

        # mode missing -> 422
        r = client.delete("/api/todos")
        assert r.status_code == 422

        # invalid mode -> 422 (Literal validation)
        r = client.delete("/api/todos?mode=unknown")
        assert r.status_code == 422

        # patch missing body field -> 422
        todo = client.post("/api/todos", json={"title": "a"}).json()
        r = client.patch(f"/api/todos/{todo['id']}", json={})
        assert r.status_code == 422

