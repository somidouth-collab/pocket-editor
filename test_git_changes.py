"""Real Git change-list and read-only diff checks; no remote access."""
from pathlib import Path
import subprocess
import tempfile
import time
import unittest
import tkinter as tk
from pocket_editor_plugins.git_project import GitRunner,changed_paths,GitProject
from pocket_editor_plugins._git_changes import describe,matches,summary,preview
import pocket_editor as core
import test_command_palette as fixtures


class ChangeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.folder=Path(self.temp.name);self.runner=GitRunner()
        for args in (['init'],['config','user.name','Test'],['config','user.email','test@example.invalid']):self.runner.run(self.folder,args)
        (self.folder/'modified.txt').write_text('original\n');(self.folder/'removed.txt').write_text('remove me\n')
        self.runner.run(self.folder,['add','.']);self.runner.run(self.folder,['commit','-m','Initial'])
    def tearDown(self):self.runner.close();self.temp.cleanup()
    def rows(self):return changed_paths(self.runner.run(self.folder,['status','--porcelain=v1','-z','--untracked-files=all'])[0])
    def test_all_saved_changes_and_staged_unstaged_views(self):
        (self.folder/'modified.txt').write_text('staged\n');self.runner.run(self.folder,['add','modified.txt'])
        (self.folder/'modified.txt').write_text('unstaged\n');(self.folder/'removed.txt').unlink()
        (self.folder/'new.txt').write_text('new\n')
        rows=self.rows();counts=summary(rows)
        self.assertEqual(counts['total'],3);self.assertEqual(counts['staged'],1)
        self.assertEqual(counts['unstaged'],2);self.assertEqual(counts['untracked'],1)
        row=next(row for row in rows if row[1]=='modified.txt');result=preview(self.runner,self.folder,row)
        self.assertIn('+staged',result['Staged']);self.assertIn('+unstaged',result['Unstaged'])
        self.assertEqual(describe('MM'),'Modified')
        self.assertTrue(matches(row,'MODIFIED','Staged'));self.assertFalse(matches(row,'missing'))
        self.assertEqual(len([r for r in rows if matches(r,scope='Untracked')]),1)
    def test_rename_literal_filename_and_untracked_preview_do_not_stage(self):
        self.runner.run(self.folder,['mv','modified.txt','renamed [file].txt'])
        (self.folder/'new [a].txt').write_text('new contents\n')
        before=self.runner.run(self.folder,['status','--porcelain=v1','-z','--untracked-files=all'])[0]
        rows=self.rows();rename=next(row for row in rows if 'R' in row[0])
        self.assertIn('renamed [file].txt',rename[2]);self.assertTrue(matches(rename,'modified'))
        self.assertIn('renamed',preview(self.runner,self.folder,rename)['Staged'])
        row=next(row for row in rows if row[1]=='new [a].txt');self.assertEqual(preview(self.runner,self.folder,row)['Untracked'],'new contents\n')
        self.assertEqual(before,self.runner.run(self.folder,['status','--porcelain=v1','-z','--untracked-files=all'])[0])


class ChangeGuiTests(unittest.TestCase):
    def setUp(self):
        fixtures.PaletteTests.setUp(self)
        self.repo=core.PLUGIN_DIR/'repo';self.repo.mkdir()
        self.api=core.PluginAPI(self.editor,'git_project');self.editor.plugin_apis['git_project']=self.api
        self.panel=GitProject(self.api);self.panel.ensure_repository(self.repo);self.panel.show()
        self.wait_idle()
    tearDown=fixtures.PaletteTests.tearDown
    def wait_idle(self):
        end=time.monotonic()+6
        while self.panel.busy and time.monotonic()<end:self.root.update();time.sleep(.01)
        self.root.update();self.assertFalse(self.panel.busy)
    def test_full_list_filters_and_file_preview(self):
        (self.repo/'first.txt').write_text('first\n');(self.repo/'second.css').write_text('body {}\n')
        self.panel.refresh();self.wait_idle();self.assertEqual(len(self.panel.rows),2)
        self.panel.query.set('second');self.assertEqual(len(self.panel.rows),1)
        self.panel.query.set('');self.panel.scope.set('Untracked');self.assertEqual(len(self.panel.rows),2)
        item=next(item for item,paths in self.panel.rows.items() if paths==['first.txt'])
        self.panel.tree.selection_set(item);self.panel.view_diff();self.wait_idle()
        self.assertTrue(self.panel.diff_window.winfo_exists())
        self.assertIn('2 files',self.panel.change_summary.get())
        self.root.after_cancel(self.panel.job);self.panel.job=None
        self.panel.next_refresh=0;self.panel.poll();self.wait_idle()
        self.assertEqual(self.panel.rows[self.panel.tree.selection()[0]],['first.txt'])
