"""Pruebas de autenticación, CORS y aislamiento por usuario."""
from __future__ import annotations

import uuid


def _register(client, username: str | None = None) -> dict:
    username = username or f"user_{uuid.uuid4().hex[:8]}"
    response = client.post(
        "/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "Password123!",
            "full_name": "Usuario de prueba",
        },
    )
    assert response.status_code == 200, response.text
    body = response.json()
    body["username"] = username
    return body


def _headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_registro_validacion_login_y_proteccion(client):
    short = client.post(
        "/register",
        json={
            "username": "corta",
            "email": "corta@example.com",
            "password": "123",
        },
    )
    assert short.status_code == 422

    created = _register(client)
    duplicate = client.post(
        "/register",
        json={
            "username": created["username"],
            "email": f"otro_{created['username']}@example.com",
            "password": "Password123!",
        },
    )
    assert duplicate.status_code == 400

    bad_login = client.post(
        "/login", json={"username": created["username"], "password": "incorrecta"}
    )
    assert bad_login.status_code == 401

    good_login = client.post(
        "/login", json={"username": created["username"], "password": "Password123!"}
    )
    assert good_login.status_code == 200
    token = good_login.json()["access_token"]

    assert client.get("/projects").status_code == 401
    assert client.get("/projects", headers={"Authorization": "Bearer invalido"}).status_code == 401
    ok = client.get("/projects", headers=_headers(token))
    assert ok.status_code == 200
    assert ok.json() == []


def test_cors_restrictivo(client):
    allowed = client.get("/health", headers={"Origin": "http://localhost:8501"})
    assert allowed.status_code == 200
    assert allowed.headers.get("access-control-allow-origin") == "http://localhost:8501"

    blocked = client.get("/health", headers={"Origin": "https://evil.example"})
    assert blocked.status_code == 200
    assert "access-control-allow-origin" not in blocked.headers


def test_flujo_completo_y_aislamiento_entre_usuarios(client, tmp_storage):
    alice = _register(client)
    bob = _register(client)
    alice_headers = _headers(alice["access_token"])
    bob_headers = _headers(bob["access_token"])

    project = client.post(
        "/projects",
        headers=alice_headers,
        json={"project_name": "Ventas", "description": "Prueba"},
    )
    assert project.status_code == 200
    project_id = project.json()["id"]

    csv_data = (
        "identificador,Monto,Region,Fecha Pedido,Producto,Cantidad\n"
        "C1,$500,Norte ,01/01/2023,Laptop,1\n"
        "C2,750,Sur,02/01/2023,Mouse,3\n"
        "C2,750,Sur,02/01/2023,Mouse,3\n"
        "C3,,Este,03/01/2023,Teclado,2\n"
    ).encode("utf-8")

    # Un usuario no puede subir archivos al proyecto de otro.
    forbidden = client.post(
        f"/upload_file?project_id={project_id}",
        headers=bob_headers,
        files={"file": ("ventas.csv", csv_data, "text/csv")},
    )
    assert forbidden.status_code == 404

    # El nombre original se sanea (sin componentes de ruta).
    upload = client.post(
        f"/upload_file?project_id={project_id}",
        headers=alice_headers,
        files={"file": ("../../ventas.csv", csv_data, "text/csv")},
    )
    assert upload.status_code == 200, upload.text
    upload_body = upload.json()
    assert upload_body["filename"] == "ventas.csv"
    file_id = upload_body["file_id"]
    profile = upload_body["profile"]
    assert profile["column_count"] == 6
    assert profile["sampled_rows"] == 4
    assert profile["potential_errors_detected"]

    unsupported = client.post(
        f"/upload_file?project_id={project_id}",
        headers=alice_headers,
        files={"file": ("notas.txt", b"hola", "text/plain")},
    )
    assert unsupported.status_code == 400

    generated = client.post(
        f"/etl_plan/generate?file_id={file_id}&plan_name=Limpieza",
        headers=alice_headers,
    )
    assert generated.status_code == 200, generated.text
    plan_id = generated.json()["plan_id"]
    plan = generated.json()["plan"]
    assert plan["column_mapping"]["Monto"] == "total_amount"
    assert plan["steps"]

    # Bob no puede ver ni ejecutar el plan de Alice.
    assert client.get(f"/etl_plan/{plan_id}", headers=bob_headers).status_code == 404
    assert client.post(f"/etl_plan/{plan_id}/execute", headers=bob_headers).status_code == 404

    # Guardar una versión editada incrementa la versión y cambia el id.
    updated = client.put(
        f"/etl_plan/{plan_id}", headers=alice_headers, json=plan
    )
    assert updated.status_code == 200
    assert updated.json()["new_version"] == 2
    new_plan_id = updated.json()["plan_id"]
    assert new_plan_id != plan_id

    executed = client.post(
        f"/etl_plan/{new_plan_id}/execute", headers=alice_headers
    )
    assert executed.status_code == 200, executed.text
    result = executed.json()
    assert result["success"] is True
    assert result["statistics"]["original_rows"] == 4
    assert result["statistics"]["final_rows"] == 3
    output = __import__("pathlib").Path(result["output_parquet_path"])
    assert output.exists()
    assert str(output).startswith(str(tmp_storage / "processed"))

    # Validación del plan al actualizar
    bad_plan = client.put(
        f"/etl_plan/{new_plan_id}",
        headers=alice_headers,
        json={"steps": []},
    )
    assert bad_plan.status_code == 400
