import os
import ssl
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.database import database_connect_args

VERIFIED_URL = "postgresql+asyncpg://user@db.example.com/ascent?ssl=verify-full"


class DatabaseTlsTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(Path, "home", return_value=self.home))
        self.enterContext(patch.dict(os.environ))
        os.environ.pop("PGSSLROOTCERT", None)

    def test_system_roots_preserve_certificate_and_hostname_checks(self):
        context = database_connect_args(VERIFIED_URL)["ssl"]
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(context.check_hostname)
        self.assertNotIn("PGSSLROOTCERT", os.environ)

    def test_explicit_ca_path_is_left_to_asyncpg_even_if_missing(self):
        os.environ["PGSSLROOTCERT"] = str(self.home / "missing.pem")
        self.assertEqual(database_connect_args(VERIFIED_URL), {})

    def test_postgresql_root_file_takes_precedence(self):
        cert = self.home / ".postgresql" / "root.crt"
        cert.parent.mkdir()
        cert.touch()
        self.assertEqual(database_connect_args(VERIFIED_URL), {})

    def test_other_connection_modes_keep_driver_defaults(self):
        for query in ("", "?ssl=disable", "?ssl=require", "?ssl=verify-ca", "?host=/tmp/ascent"):
            with self.subTest(query=query):
                self.assertEqual(database_connect_args("postgresql+asyncpg:///ascent" + query), {})
