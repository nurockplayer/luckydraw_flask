from pathlib import Path

import pytest

from db import db
from models import History, Restaurant


@pytest.fixture
def app(tmp_path, monkeypatch):
    from flask import Flask

    instance = tmp_path / "instance"
    instance.mkdir()
    (instance / "local.cfg").write_text(
        'SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"\n'
        'SQLALCHEMY_TRACK_MODIFICATIONS = False\n',
        encoding="utf-8",
    )
    original_init = Flask.__init__

    def isolated_instance(self, *args, **kwargs):
        kwargs["instance_path"] = str(instance)
        return original_init(self, *args, **kwargs)

    monkeypatch.setattr(Flask, "__init__", isolated_instance)
    from app import app as application
    application.config["TESTING"] = True
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200


def test_empty_draw_redirects_to_create(client):
    response = client.get("/draw/")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/restaurant/create/")


def test_restaurant_creation_and_draw(client, app):
    response = client.post(
        "/restaurant/create/",
        data={"name": "Test", "desc": "A test", "site_url": "https://example.com"},
    )
    assert response.status_code == 302
    assert client.get("/draw/").status_code == 200
    with app.app_context():
        restaurant = db.session.query(Restaurant).filter_by(name="Test").one()
        assert restaurant.draw == 1
        assert db.session.query(History).count() == 1


def test_restaurant_delete_cascades_history(client, app):
    client.post(
        "/restaurant/create/",
        data={"name": "Test", "desc": "A test", "site_url": "https://example.com"},
    )
    client.get("/draw/")
    with app.app_context():
        restaurant_id = db.session.query(Restaurant).filter_by(name="Test").one().id

    assert client.get(f"/restaurant/delete/?id={restaurant_id}").status_code == 302
    with app.app_context():
        assert db.session.query(Restaurant).count() == 0
        assert db.session.query(History).count() == 0


def test_default_timestamps_are_callable():
    assert callable(History.__table__.c.create_at.default.arg)
