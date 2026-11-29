"""Nonblocking published-release notifications, with explicit user-controlled updates."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import time
import tkinter as tk
from tkinter import messagebox,ttk
import webbrowser
from release_probe import current_version,version_key


class UpdateNotifier:
    def __init__(self,editor):
        self.editor,self.root=editor,editor.root;self.current=current_version(Path(__file__).parent)
        self.path=editor.settings_path.with_name('pocket_editor_updates_settings.json')
        self.config={'automatic':True,'skipped':'','remind_after':0,'remind_version':''};self.closed=False;self.job=None;self.process=None
        self.directory=None;self.manual=False;self.latest=None;self.shown=set();self.window=None;self.settings_window=None
        try:
            saved=json.loads(self.path.read_text(encoding='utf-8'))
            if isinstance(saved,dict):
                if type(saved.get('automatic')) is bool:self.config['automatic']=saved['automatic']
                for key in ('skipped','remind_version'):
                    if isinstance(saved.get(key),str):self.config[key]=saved[key]
                if type(saved.get('remind_after')) in (int,float):self.config['remind_after']=saved['remind_after']
        except (OSError,ValueError):pass
        self.automatic=tk.BooleanVar(self.root,self.config['automatic'])
        self.banner=ttk.Frame(self.root,padding=(12,6));self.message=tk.StringVar(self.root)
        ttk.Label(self.banner,textvariable=self.message).pack(side='left',fill='x',expand=True)
        for label,callback in (('Details',self.details),('Later',self.later),('Skip version',self.skip)):
            ttk.Button(self.banner,text=label,command=callback).pack(side='right',padx=3)
        self.destroy_binding=self.root.bind('<Destroy>',lambda event:self.close() if event.widget is self.root else None,add='+')

    def save(self):
        self.config['automatic']=self.automatic.get()
        try:self.editor.write_data(self.path,(json.dumps(self.config,indent=2)+'\n').encode('utf-8'))
        except OSError as error:messagebox.showerror('Update preferences',str(error),parent=self.root)
        if self.process is None:
            if not self.automatic.get() and self.job is not None:self.root.after_cancel(self.job);self.job=None
            elif self.automatic.get():self.start()

    def start(self):
        if not self.closed and self.automatic.get() and self.job is None:self.job=self.root.after(8000,self.scheduled)

    def scheduled(self):
        self.job=None
        if not self.closed and self.automatic.get():self.check()

    def check(self,manual=False):
        if self.closed:return
        if self.process is not None:self.manual=self.manual or manual;return
        self.manual=manual
        if self.job is not None:self.root.after_cancel(self.job);self.job=None
        self.directory=tempfile.TemporaryDirectory(prefix='pocket-update-check-');self.result_path=Path(self.directory.name)/'result.json'
        try:
            self.process=subprocess.Popen([sys.executable,'-B',str(Path(__file__).with_name('release_probe.py')),str(self.result_path)],
                stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0) if os.name=='nt' else 0)
        except OSError as error:
            self.directory.cleanup();self.directory=None
            if manual:messagebox.showerror('Check for updates',str(error),parent=self.root)
            self.schedule_next();return
        self.started=time.monotonic();self.job=self.root.after(200,self.poll)

    def poll(self):
        self.job=None
        if self.closed:return
        if self.process.poll() is None and time.monotonic()-self.started<20:
            self.job=self.root.after(200,self.poll);return
        try:
            if self.process.poll() is None:self.process.kill();self.process.wait(timeout=2)
            result=json.loads(self.result_path.read_text(encoding='utf-8'))
            self.handle(result,self.manual)
        except (OSError,ValueError,subprocess.TimeoutExpired) as error:
            if self.manual:messagebox.showwarning('Check for updates','Could not check releases. '+str(error),parent=self.root)
        finally:
            self.process=None;self.directory.cleanup();self.directory=None;self.schedule_next()

    def schedule_next(self):
        if not self.closed and self.automatic.get():self.job=self.root.after(6*60*60*1000,self.scheduled)

    def handle(self,result,manual=False):
        if result.get('error'):
            if manual:messagebox.showwarning('Check for updates',result['error'],parent=self.root)
            return
        latest=result.get('latest');newer=version_key(latest)>version_key(self.current)
        if not newer:
            if manual:messagebox.showinfo('Check for updates',f'Pocket Editor {self.current} is up to date.',parent=self.root)
            return
        # Construct trusted links locally instead of opening URLs supplied by metadata.
        self.latest=dict(latest=latest,url=f'https://pypi.org/project/pocket-editor/{latest}/',
                         notes='https://github.com/somidouth-collab/pocket-editor/releases/latest')
        if not manual and (latest==self.config['skipped'] or latest in self.shown or (latest==self.config['remind_version'] and time.time()<self.config['remind_after'])):return
        self.shown.add(latest);self.message.set(f'Pocket Editor {latest} is available · installed {self.current}')
        self.banner.pack(fill='x',before=self.editor.status)
        if manual:self.details()

    def hide(self):self.banner.pack_forget()
    def later(self):
        self.config['remind_after']=time.time()+86400
        if self.latest:
            self.config['remind_version']=self.latest['latest'];self.shown.discard(self.latest['latest'])
        self.save();self.hide()
    def skip(self):
        if self.latest:self.config['skipped']=self.latest['latest']
        self.save();self.hide()

    def preferences(self):
        if self.settings_window is not None and self.settings_window.winfo_exists():self.settings_window.lift();return
        self.settings_window=dialog=tk.Toplevel(self.root);dialog.title('Update notifications');dialog.transient(self.root)
        body=ttk.Frame(dialog,padding=18);body.pack(fill='both',expand=True)
        ttk.Label(body,text=f'Installed Pocket Editor: {self.current}').pack(anchor='w',pady=5)
        ttk.Checkbutton(body,text='Automatically check for published updates',variable=self.automatic,command=self.save).pack(anchor='w',pady=8)
        ttk.Label(body,text='Checks shortly after startup, then every six hours.\nNo automatic installation or project uploads.',wraplength=420).pack(anchor='w')
        ttk.Button(body,text='Check now',command=lambda:self.check(manual=True)).pack(fill='x',pady=10)
        ttk.Button(body,text='Close',command=dialog.destroy).pack(anchor='e')

    def details(self):
        if self.latest is None:return
        if self.window is not None and self.window.winfo_exists():self.window.lift();return
        self.window=dialog=tk.Toplevel(self.root);dialog.title('Pocket Editor update');dialog.transient(self.root)
        body=ttk.Frame(dialog,padding=18);body.pack(fill='both',expand=True)
        ttk.Label(body,text=f"Pocket Editor {self.latest['latest']} is available",style='Title.TLabel').pack(anchor='w')
        ttk.Label(body,text=f'Installed: {self.current}\nUpgrade in your terminal, then restart the editor.').pack(anchor='w',pady=10)
        entry=ttk.Entry(body,width=45);entry.insert(0,'pipx upgrade pocket-editor');entry.configure(state='readonly');entry.pack(fill='x',pady=5)
        def copy():self.root.clipboard_clear();self.root.clipboard_append('pipx upgrade pocket-editor')
        ttk.Button(body,text='Copy upgrade command',command=copy).pack(fill='x',pady=3)
        ttk.Button(body,text='Release notes / source downloads',command=lambda:webbrowser.open(self.latest['notes'])).pack(fill='x',pady=3)
        ttk.Button(body,text='Open PyPI release',command=lambda:webbrowser.open(self.latest['url'])).pack(fill='x',pady=3)
        ttk.Checkbutton(body,text='Check automatically for new releases',variable=self.automatic,command=self.save).pack(anchor='w',pady=10)
        ttk.Label(body,text='Source installs: download the new source release.\nPrevious version folders retain their settings and drafts.',wraplength=430).pack(anchor='w',pady=5)
        ttk.Button(body,text='Close',command=dialog.destroy).pack(anchor='e')

    def close(self):
        if self.closed:return
        self.closed=True
        if self.job is not None:
            try:self.root.after_cancel(self.job)
            except tk.TclError:pass
        if self.process is not None and self.process.poll() is None:
            self.process.terminate()
            try:self.process.wait(timeout=1)
            except subprocess.TimeoutExpired:self.process.kill()
        if self.directory is not None:self.directory.cleanup()
        try:self.root.unbind('<Destroy>',self.destroy_binding)
        except tk.TclError:pass
