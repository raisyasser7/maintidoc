"""Métadonnées des éléments indexés.

- PostgresMeta : table `elements` dans PostgreSQL (cible du cahier des charges).
- JsonlMeta : fichier data/elements.jsonl (tests et mode local).
Les deux sont alimentés par l'ingestion ; la recherche lit la charge utile Qdrant, l'API lit
ce registre pour retrouver l'image d'un élément ou d'une page et ses groupes d'accès.
"""
from __future__ import annotations

import json
from pathlib import Path

from src.config import DONNEES, env

COLONNES = ["uid", "document_id", "element_id", "version", "page", "type_element", "famille_equipement",
            "equipement_id", "type_document", "titre_document", "groupes_acces", "usage_test",
            "source_extraction", "uri_image", "uri_page", "texte", "index_version"]


class JsonlMeta:
    def __init__(self, fichier: Path = DONNEES / "elements.jsonl"):
        self.fichier = Path(fichier)
        self._cache = None

    def remplacer_tout(self, payloads: list[dict]) -> None:
        self.fichier.parent.mkdir(parents=True, exist_ok=True)
        with open(self.fichier, "w", encoding="utf-8") as f:
            for p in payloads:
                f.write(json.dumps({c: p.get(c) for c in COLONNES}, ensure_ascii=False) + "\n")
        self._cache = None

    def _tous(self) -> dict[str, dict]:
        if self._cache is None:
            self._cache = {}
            if self.fichier.exists():
                for ligne in self.fichier.read_text(encoding="utf-8").splitlines():
                    d = json.loads(ligne)
                    self._cache[d["uid"]] = d
        return self._cache

    def element(self, uid: str) -> dict | None:
        return self._tous().get(uid)

    def tous(self) -> list[dict]:
        return list(self._tous().values())

    def page(self, document_id: str, page: int) -> dict | None:
        return next((d for d in self._tous().values() if d["document_id"] == document_id and d["page"] == page), None)


class PostgresMeta:
    def __init__(self):
        import psycopg
        self.conn = psycopg.connect(host=env("POSTGRES_HOST", "localhost"), port=env("POSTGRES_PORT", "5432"),
                                    dbname=env("POSTGRES_DB", "maintidoc"), user=env("POSTGRES_USER", "maintidoc"),
                                    password=env("POSTGRES_PASSWORD"), autocommit=True)
        self.conn.execute("""CREATE TABLE IF NOT EXISTS elements (
            uid TEXT PRIMARY KEY, document_id TEXT NOT NULL, element_id TEXT NOT NULL, version TEXT,
            page INT, type_element TEXT, famille_equipement TEXT, equipement_id JSONB, type_document TEXT,
            titre_document TEXT, groupes_acces JSONB NOT NULL, usage_test JSONB, source_extraction TEXT,
            uri_image TEXT, uri_page TEXT, texte TEXT, index_version TEXT)""")
        self.conn.execute("CREATE INDEX IF NOT EXISTS elements_doc_page ON elements(document_id, page)")

    def remplacer_tout(self, payloads: list[dict]) -> None:
        from psycopg.types.json import Jsonb
        with self.conn.transaction():
            self.conn.execute("TRUNCATE elements")
            with self.conn.cursor() as cur:
                cur.executemany(
                    f"INSERT INTO elements ({','.join(COLONNES)}) VALUES ({','.join(['%s'] * len(COLONNES))})",
                    [[Jsonb(p[c]) if isinstance(p.get(c), list) else p.get(c) for c in COLONNES] for p in payloads])

    def _ligne(self, sql: str, params) -> dict | None:
        cur = self.conn.execute(sql, params)
        r = cur.fetchone()
        return dict(zip([c.name for c in cur.description], r)) if r else None

    def tous(self) -> list[dict]:
        cur = self.conn.execute(f"SELECT {','.join(COLONNES)} FROM elements ORDER BY uid")
        noms = [c.name for c in cur.description]
        return [dict(zip(noms, r)) for r in cur.fetchall()]

    def element(self, uid: str) -> dict | None:
        return self._ligne(f"SELECT {','.join(COLONNES)} FROM elements WHERE uid=%s", (uid,))

    def page(self, document_id: str, page: int) -> dict | None:
        return self._ligne(f"SELECT {','.join(COLONNES)} FROM elements WHERE document_id=%s AND page=%s LIMIT 1",
                           (document_id, page))


def ouvrir_meta():
    return JsonlMeta() if env("STOCKAGE", "services") == "local" else PostgresMeta()
