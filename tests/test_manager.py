"""Real Git operations against a temporary bare remote. No accounts or live deployments."""
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from build import configuration, render
from editor_publish import Publisher, find_git
from editor_store import DeskError, encoded


class ManagementTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.repo = self.base/"source"
        self.repo.mkdir()
        self.remote = self.base/"remote"
        self.g = find_git()
        def run(*args):
            subprocess.run([self.g,*args],cwd=self.repo,check=True,capture_output=True)
        run("init","-q","-b","main")
        run("config","user.name","Editor Test")
        run("config","user.email","test@localhost")
        run("config","core.autocrlf","false")
        for name in ("site","modules","config"):
            shutil.copytree(ROOT/name,self.repo/name)
        (self.repo/".gitignore").write_text(".local-admin/\n")
        run("add","--","site","modules","config",".gitignore")
        run("commit","-qm","base")
        run("init","--bare","-b","main",str(self.remote))
        self.pub = Publisher(self.repo)
        self.pub.git("remote","add","origin",self.remote.as_posix())
        self.pub.git("push","-u","origin","main")
        self.addCleanup(patch.stopall)
        patch("editor_publish.ALLOWED_REMOTES",{self.remote.as_posix()}).start()
        self.draft = self.pub.drafts
        self.head = self.pub.head()
        self.original = self.draft.source()
        self.data = copy.deepcopy(self.original)
        self.data["site"]["title"]="確認用"
        self.initial = self.draft.revision(self.head)

    def save(self):
        self.draft.save(self.head,self.initial,self.data)
        return self.draft.revision(self.head)

    def test_drafts_backup_restore_and_stale_tab(self):
        revision = self.save()
        self.assertEqual(self.draft.source(),self.original)
        with self.assertRaises(DeskError):
            self.draft.save(self.head,self.initial,self.original)
        self.draft.restore(self.head,revision,self.draft.list_backups()[0])
        self.assertEqual(self.draft.load()["data"],self.original)
        self.assertEqual(len(self.draft.list_backups()),2)

    def test_invalid_and_unrelated_changes_stop(self):
        invalid=copy.deepcopy(self.data)
        invalid["site"]["position"]=9999
        with self.assertRaises(DeskError):
            self.draft.save(self.head,self.initial,invalid)
        rev=self.save()
        (self.repo/"unreviewed.txt").write_text("private")
        with self.assertRaises(DeskError):
            self.pub.review(rev)
        self.assertEqual(self.pub.head(),self.head)

    def advance_remote(self):
        other=self.base/"other"
        self.pub.git("clone","--quiet",self.remote.as_posix(),str(other))
        (other/"ai-edit.txt").write_text("concurrent change")
        self.pub.git("add","ai-edit.txt",cwd=other)
        self.pub.git("-c","user.name=Test","-c","user.email=test@localhost","commit","-qm","other",cwd=other)
        self.pub.git("push","origin","main",cwd=other)

    def test_concurrent_change_protects_draft_then_fast_forward(self):
        rev=self.save()
        self.advance_remote()
        with self.assertRaises(DeskError):
            self.pub.sync(rev)
        with self.assertRaises(DeskError):
            self.pub.review(rev)
        self.assertEqual(self.draft.load()["data"],self.data)
        self.draft.discard(self.head,rev)
        backup=self.draft.list_backups()[0]
        self.pub.sync(self.draft.revision(self.head))
        self.assertNotEqual(self.pub.head(),self.head)
        self.draft.restore(self.pub.head(),self.draft.revision(self.pub.head()),backup)
        self.assertEqual(self.draft.load()["data"],self.data)

    def test_confirmed_exact_commit_then_verify_actions_and_page(self):
        rev=self.save()
        review=self.pub.review(rev)
        self.assertEqual(set(review["diff"]),{"config/site.json"})
        with self.assertRaises(DeskError):
            self.pub.publish(rev,"wrong",lambda msg:None)
        target=self.base/"built"
        render(self.repo,target,self.data)
        with patch.object(self.pub,"verify_candidate"), patch("editor_publish.request",side_effect=DeskError("未確認")):
            with self.assertRaisesRegex(DeskError,"未確認"):
                self.pub.publish(rev,review["confirmation"],lambda msg:None)
        sha=self.pub.pending()["sha"]
        self.assertFalse(self.pub.pending()["complete"])
        self.assertEqual(self.pub.git("diff","--name-only",self.head,sha),"config/site.json")
        self.assertEqual(self.pub.head(),self.head)
        self.assertTrue(self.draft.load())
        run={"id":12,"head_sha":sha,"head_branch":"main","status":"completed","conclusion":"success",
             "html_url":"https://github.com/example","run_attempt":1}
        with patch("editor_publish.request",return_value={"workflow_runs":[{**run,"conclusion":"failure"}]}):
            with self.assertRaises(DeskError):
                self.pub.check_result(lambda msg:None)
        self.assertFalse(self.pub.pending()["complete"])
        result=[{"workflow_runs":[run]},{"jobs":[{"name":"deploy","conclusion":"success"}]},
                (target/"index.html").read_bytes(), (target/"modules/years/index.html").read_bytes()]
        with patch("editor_publish.request",side_effect=result):
            self.pub.check_result(lambda msg:None)
        self.assertEqual(self.pub.head(),sha)
        self.assertEqual(self.draft.source(),self.data)
        self.assertIsNone(self.draft.load())
        self.assertTrue(self.pub.pending()["complete"])

    def test_failed_checks_never_commit_or_push(self):
        rev=self.save()
        with patch.object(self.pub,"verify_candidate",side_effect=DeskError("テスト失敗")):
            with self.assertRaises(DeskError):
                self.pub.publish(rev,self.pub.review(rev)["confirmation"],lambda msg:None)
        self.assertEqual(self.pub.remote(),self.head)
        self.assertEqual(self.draft.load()["data"],self.data)

    def test_explicitly_prepared_feature_requires_review_and_preserves_private_event(self):
        (self.repo/"feature.txt").write_text("prepared feature")
        self.pub.git("add","--","feature.txt")
        self.pub.git("commit","-qm","feature")
        local = self.pub.head()
        private_event = {"id":"test-manager-private-event","year":2021,"title":"Local test","visible":False}
        self.data["events"].append(private_event)
        rev = self.draft.revision(local)
        self.draft.save(local,rev,self.data)
        rev = self.draft.revision(local)
        with self.assertRaises(DeskError):
            self.pub.review(rev)
        self.pub.git("update-ref","refs/suzuka-admin/prepared",local)
        review = self.pub.review(rev)
        self.assertIn("feature.txt",review["diff"]["更新の差分"])
        self.assertNotIn("config/events.json",review["settings"])
        target = self.base/"built"
        render(self.repo,target,self.data)
        def request(url, raw=False):
            sha = self.pub.pending()["sha"]
            if raw:
                path = "modules/years/index.html" if "modules/years" in url else "index.html"
                return (target/path).read_bytes()
            if "/jobs" in url:
                return {"jobs":[{"name":"deploy","conclusion":"success"}]}
            return {"workflow_runs":[{"id":12,"head_sha":sha,"head_branch":"main","status":"completed",
                                      "conclusion":"success","html_url":"https://example.invalid","run_attempt":1}]}
        with patch.object(self.pub,"verify_candidate"), patch("editor_publish.request",side_effect=request):
            self.pub.publish(rev,review["confirmation"],lambda msg:None)
        committed_events = json.loads(self.pub.git("show","HEAD:config/events.json"))
        self.assertEqual(committed_events, self.original["events"])
        self.assertEqual(self.draft.source()["events"],self.data["events"])
