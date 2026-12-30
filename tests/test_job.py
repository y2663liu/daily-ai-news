"""Exercise the CLI orchestration with no network or real configuration."""

import datetime as dt
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import daily_ai_news as app
from news_utils import Article, ReportError


class JobTests(unittest.TestCase):
    def setUp(self):
        now = dt.datetime.now(dt.timezone.utc)
        self.articles = [
            Article(f"示例{i}", f"https://example.org/{i}", "Test", now, "") for i in range(8)
        ]
        self.args = SimpleNamespace(preview=False, local_only=False)
        self.start(patch.dict(os.environ, {"OPENAI_API_KEY": "mock", "SAVE_TO_GOOGLE": "true"}, clear=True))
        self.start(patch.object(app, "options", return_value=self.args))
        self.collect = self.start(patch.object(app, "collect", return_value=(self.articles, 24)))
        self.write = self.start(patch.object(app, "save_report"))
        self.model = self.start(patch.object(app, "request_report", return_value="摘要"))

    def start(self, patcher):
        self.addCleanup(patcher.stop)
        return patcher.start()

    def test_preview_skips_model_and_cloud(self):
        self.args.preview = True
        app.job()
        self.model.assert_not_called()
        self.assertFalse(self.write.call_args.kwargs["upload"])
        title, body = self.write.call_args.args
        self.assertTrue(title.endswith("_预览"))
        self.assertEqual(body.count("- URL："), 5)

    def test_full_digest_uses_custom_title_and_respects_local_only(self):
        self.args.local_only = True
        os.environ["DOC_TITLE_PREFIX"] = "示例"
        app.job()
        title = self.model.call_args.args[1]
        self.assertTrue(title.startswith("示例_"))
        self.assertEqual(self.write.call_args.args, (title, "摘要"))
        self.assertFalse(self.write.call_args.kwargs["upload"])
        self.assertEqual(self.model.call_args.args[-2:], (5, 5))

    def test_keyless_run_creates_index(self):
        os.environ.pop("OPENAI_API_KEY")
        app.job()
        self.model.assert_not_called()
        self.assertTrue(self.write.call_args.args[0].endswith("_索引"))

    def test_failed_model_cannot_overwrite_full_digest(self):
        self.model.side_effect = ReportError("Invalid structure")
        with self.assertLogs(app.log, "WARNING"):
            app.job()
        self.assertTrue(self.write.call_args.args[0].endswith("_索引"))
        self.assertTrue(self.write.call_args.kwargs["upload"])


if __name__ == "__main__":
    unittest.main()
