"""Offline release metadata and actual Tk notification preference checks."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import release_probe
import test_command_palette as fixtures


class ReleaseTests(unittest.TestCase):
    def test_stable_published_non_yanked_release_selected(self):
        data={'info':{'name':'pocket-editor'},'releases':{'2026.11.27':[{'yanked':False}],
             '2026.11.29':[{'yanked':False}], '2026.12.1rc1':[{}], '2027.1.1':[{'yanked':True}], '2027.2.1':[]}}
        info=release_probe.release_info(data)
        self.assertEqual(info['latest'],'2026.11.29');self.assertIn('pypi.org/project/pocket-editor/',info['url'])
        self.assertTrue(release_probe.version_key('2026.12.01')>release_probe.version_key('2026.11.29'))
        self.assertEqual(release_probe.version_key('2026.12.01'),release_probe.version_key('2026.12.1'))
        with self.assertRaises(ValueError):release_probe.release_info({'info':{'name':'another-project'}})
    def test_source_version_reads_release_metadata(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'packaging/pocket_editor_app/__init__.py';path.parent.mkdir(parents=True);path.write_text('__version__="2026.11.27"')
            self.assertEqual(release_probe.current_version(folder),'2026.11.27')
    def test_transport_is_bounded_and_uses_fixed_public_endpoint(self):
        from unittest.mock import MagicMock
        response=MagicMock();response.__enter__.return_value=response
        response.read.return_value=json.dumps({'info':{'name':'pocket-editor'},'releases':{'2026.11.29':[{}]}}).encode()
        with patch.object(release_probe.urllib.request,'urlopen',return_value=response) as opened:
            self.assertEqual(release_probe.check_release()['latest'],'2026.11.29')
            request=opened.call_args.args[0];self.assertEqual(request.full_url,release_probe.FEED)
            self.assertEqual(opened.call_args.kwargs['timeout'],10)


class NotificationTests(unittest.TestCase):
    setUp=fixtures.PaletteTests.setUp
    tearDown=fixtures.PaletteTests.tearDown
    def test_notification_skip_and_next_release(self):
        updates=self.editor.updates;updates.current='2026.11.27'
        updates.handle({'latest':'2026.11.29'});self.assertTrue(updates.banner.winfo_manager())
        updates.skip();self.assertFalse(updates.banner.winfo_manager())
        updates.handle({'latest':'2026.11.29'});self.assertFalse(updates.banner.winfo_manager())
        updates.handle({'latest':'2026.12.1'});self.assertTrue(updates.banner.winfo_manager())
        saved=json.loads(updates.path.read_text());self.assertEqual(saved['skipped'],'2026.11.29')
    def test_later_applies_only_to_that_version_and_disabled_checks_remain_off(self):
        updates=self.editor.updates;updates.current='2026.11.27'
        updates.handle({'latest':'2026.11.29'});updates.later()
        updates.handle({'latest':'2026.11.29'});self.assertFalse(updates.banner.winfo_manager())
        updates.handle({'latest':'2026.12.1'});self.assertTrue(updates.banner.winfo_manager())
        updates.automatic.set(False);updates.save();self.assertIsNone(updates.job)
        updates.start();self.assertIsNone(updates.job)
    def test_current_version_has_no_automatic_popup_and_errors_are_silent(self):
        updates=self.editor.updates;updates.current='2026.11.27'
        with patch('editor_updates.messagebox.showinfo') as info,patch('editor_updates.messagebox.showwarning') as warning:
            updates.handle({'latest':'2026.11.27'});updates.handle({'error':'offline'})
            info.assert_not_called();warning.assert_not_called()
            updates.handle({'latest':'2026.11.27'},manual=True);info.assert_called_once()
        self.assertFalse(updates.banner.winfo_manager())
    def test_constructor_does_not_start_network_or_timer(self):
        self.assertIsNone(self.editor.updates.process);self.assertIsNone(self.editor.updates.job)
        self.editor.updates.start();self.assertIsNotNone(self.editor.updates.job)
        self.editor.updates.close();self.assertTrue(self.editor.updates.closed)
