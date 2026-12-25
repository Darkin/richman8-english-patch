"""The installer window. build.yml turns this into Richman8-English.exe, which needs no Python."""
import os
import queue
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

import patch

TITLE = 'Richman 8 English patch'


def licenses():
    """licenses.txt is made by collect_licenses.py and packed into the program."""
    here = os.path.dirname(os.path.abspath(__file__))
    for name in ('licenses.txt', 'LICENSE'):
        if os.path.isfile(os.path.join(here, name)):
            with open(os.path.join(here, name), encoding='utf-8') as f:
                return f.read()
    return 'See the project page.'


class Output:
    """Receives everything the patch prints, from the working thread."""

    def __init__(self, messages):
        self.messages = messages

    def write(self, text):
        self.messages.put(text)

    def flush(self):
        pass


class Window(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(TITLE)
        self.minsize(620, 420)
        self.busy = False
        self.messages = queue.Queue()
        sys.stdout = Output(self.messages)
        self.protocol('WM_DELETE_WINDOW', self.close)

        box = ttk.Frame(self, padding=14)
        box.pack(fill='both', expand=True)
        box.columnconfigure(0, weight=1)
        box.rowconfigure(4, weight=1)
        ttk.Label(box, text='Richman 8 folder (close the game first):').grid(row=0, column=0, sticky='w')
        self.folder = tk.StringVar()
        ttk.Entry(box, textvariable=self.folder).grid(row=1, column=0, sticky='ew', pady=6)
        self.browse = ttk.Button(box, text='Browse...', command=self.choose)
        self.browse.grid(row=1, column=1, padx=(8, 0))
        row = ttk.Frame(box)
        row.grid(row=2, column=0, columnspan=2, sticky='w', pady=6)
        self.install = ttk.Button(row, text='Install English', command=lambda: self.start(patch.install))
        self.install.pack(side='left')
        self.restore = ttk.Button(row, text='Back to Chinese', command=lambda: self.start(patch.uninstall))
        self.restore.pack(side='left', padx=8)
        ttk.Button(row, text='Licenses', command=self.show_licenses).pack(side='left')
        self.progress = ttk.Progressbar(box, mode='indeterminate')
        self.progress.grid(row=3, column=0, columnspan=2, sticky='ew', pady=6)
        self.log = scrolledtext.ScrolledText(box, height=12, wrap='word', state='disabled')
        self.log.grid(row=4, column=0, columnspan=2, sticky='nsew')

        found = patch.search_game(os.getcwd(), os.path.dirname(os.path.abspath(sys.argv[0])))
        if found:
            self.folder.set(os.path.normpath(found))
            print('Found the game. Check that the folder above is right, then press "Install English".')
        else:
            print('Could not find the game by itself. Press "Browse..." and choose the Richman 8 folder.\n'
                  'In Steam: right-click the game > Manage > Browse local files.')
        self.show_messages()

    def show_licenses(self):
        w = tk.Toplevel(self)
        w.title('Licenses')
        text = scrolledtext.ScrolledText(w, width=90, height=30, wrap='word')
        text.pack(fill='both', expand=True)
        text.insert('end', licenses())
        text.configure(state='disabled')

    def choose(self):
        d = filedialog.askdirectory(title='Choose the Richman 8 folder', initialdir=self.folder.get() or None)
        if d:
            self.folder.set(os.path.normpath(d))

    def start(self, action):
        self.set_busy(True)
        print('')
        threading.Thread(target=self.work, args=(action, self.folder.get().strip().strip('"')), daemon=True).start()

    def work(self, action, folder):
        """Runs in its own thread, so it must not touch the window."""
        error = patch.run(action, folder or '(no folder chosen)')
        self.messages.put((error,))

    def set_busy(self, busy):
        self.busy = busy
        for b in (self.browse, self.install, self.restore):
            b.configure(state='disabled' if busy else 'normal')
        (self.progress.start if busy else self.progress.stop)()

    def show_messages(self):
        while not self.messages.empty():
            m = self.messages.get()
            if isinstance(m, tuple):
                self.set_busy(False)
                if m[0]:
                    messagebox.showerror(TITLE, m[0])
                else:
                    messagebox.showinfo(TITLE, 'Done. You can close this window and start the game.')
                continue
            self.log.configure(state='normal')
            self.log.insert('end', m)
            self.log.see('end')
            self.log.configure(state='disabled')
        self.after(100, self.show_messages)

    def close(self):
        if self.busy:
            messagebox.showinfo(TITLE, 'Please wait until it is finished.')
        else:
            self.destroy()


def check(report):
    """Used when building: makes sure that everything the patch needs is inside the program."""
    from english_patch import pictures, translate
    for name in ('interface', 'chatter', 'story', 'names', 'scenes'):
        assert translate.table(name + '.txt')
    assert len(translate.conversations()) == 16
    assert len(patch.originals()) == 36
    assert pictures.date_cell('Mon').getbbox()
    assert 'Pillow' in licenses() and 'Python' in licenses() and 'PyInstaller' in licenses()
    w = Window()
    w.show_licenses()
    w.update()
    w.destroy()
    with open(report, 'w') as f:
        f.write('ok')


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--check':
        check(sys.argv[2])
    else:
        Window().mainloop()
