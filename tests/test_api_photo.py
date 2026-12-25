"""Une photo illisible envoyée à POST /search est refusée par un message clair (422), pas par une erreur 500."""
import io

import pytest
from PIL import Image

H = {"X-Utilisateur": "tech_froid_01"}


def _png() -> bytes:
    tampon = io.BytesIO()
    Image.effect_noise((200, 200), 80).save(tampon, "PNG")
    return tampon.getvalue()


@pytest.mark.parametrize("contenu", [b"pas une image", b"", _png()[:2000]], ids=["texte", "vide", "tronquee"])
def test_photo_illisible_refusee(api, contenu):
    r = api.post("/search", data={"question": "alarme HA"}, files={"photo": ("a.png", contenu)}, headers=H)
    assert r.status_code == 422
    assert "photo illisible" in r.json()["detail"]


def test_photo_valide_acceptee(api):
    r = api.post("/search", files={"photo": ("a.png", _png())}, headers=H)
    assert r.status_code == 200
