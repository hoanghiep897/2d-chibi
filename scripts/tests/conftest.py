"""Register test markers."""


def pytest_configure(config) -> None:  # noqa: ANN001
    config.addinivalue_line("markers", "unit: fast checks with no rendering")
    config.addinivalue_line("markers", "integration: builds the sample scene")
