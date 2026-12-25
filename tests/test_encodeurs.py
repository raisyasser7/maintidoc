"""Chargement du tokenizer SigLIP depuis un dossier accentué (sans télécharger de modèle)."""
import io

import sentencepiece as spm

from src.indexation.encodeurs import _sentencepiece_chemins_accentues


def test_sentencepiece_chemin_accentue(tmp_path):
    modele = io.BytesIO()
    spm.SentencePieceTrainer.train(sentence_iterator=iter(["alarme haute pression", "dégivrage évaporateur"] * 20),
                                   model_writer=modele, vocab_size=30, model_type="char", normalization_rule_name="identity",
                                   hard_vocab_limit=False, minloglevel=2)
    fichier = tmp_path / "IA Générative" / "spiece.model"
    fichier.parent.mkdir()
    fichier.write_bytes(modele.getvalue())

    origine = spm.SentencePieceProcessor.LoadFromFile
    sp = spm.SentencePieceProcessor()
    with _sentencepiece_chemins_accentues():
        sp.Load(str(fichier))

    assert sp.decode(sp.encode("alarme haute")) == "alarme haute"
    assert spm.SentencePieceProcessor.LoadFromFile is origine  # rien ne reste modifié ensuite
