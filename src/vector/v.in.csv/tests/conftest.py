"""Fixtures for the v.in.csv tests."""

import os
from types import SimpleNamespace

import pytest

import grass.script as gs
from grass.tools import Tools


@pytest.fixture(scope="module")
def session(tmp_path_factory):
    """Project in WGS84 so the coordinates are imported as given."""
    tmp_path = tmp_path_factory.mktemp("v_in_csv")
    project = tmp_path / "project"
    gs.create_project(project, epsg="4326")
    with gs.setup.init(project, env=os.environ.copy()) as grass_session:
        with Tools(session=grass_session) as tools:
            yield SimpleNamespace(tools=tools, tmp_path=tmp_path)
