import sys
import warnings
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pm25 import Recursos  # noqa: E402


@pytest.fixture(scope="session")
def rec():
    """Configuración, modelo guardado y series preprocesadas, cargados una sola vez."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # aviso de compatibilidad rng_state en Windows
        return Recursos.cargar()
