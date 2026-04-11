import tkinter as tk
from typing import Union
import customtkinter as ctk

class ContextMenuHelper:
    @staticmethod
    def add_paste_menu(widget: Union[tk.Entry, tk.Text, ctk.CTkEntry, ctk.CTkTextbox]):
        def show_context_menu(event):
            try:
                context_menu = tk.Menu(widget, tearoff=0)
                context_menu.add_command(label="Paste", command=lambda: paste_text())
                context_menu.add_separator()
                context_menu.add_command(label="Cut", command=lambda: cut_text())
                context_menu.add_command(label="Copy", command=lambda: copy_text())
                context_menu.add_separator()
                context_menu.add_command(label="Select All", command=lambda: select_all())
                
                context_menu.tk_popup(event.x_root, event.y_root)
            finally:
                context_menu.grab_release()
        
        def paste_text():
            try:
                if isinstance(widget, (ctk.CTkEntry, tk.Entry)):
                    widget.event_generate("<<Paste>>")
                elif isinstance(widget, (ctk.CTkTextbox, tk.Text)):
                    try:
                        clipboard_text = widget.clipboard_get()
                        try:
                            widget.insert(tk.INSERT, clipboard_text)
                        except tk.TclError:
                            widget.insert("insert", clipboard_text)
                    except Exception:
                        pass
            except Exception as e:
                pass
        
        def cut_text():
            try:
                widget.event_generate("<<Cut>>")
            except Exception:
                pass
        
        def copy_text():
            try:
                widget.event_generate("<<Copy>>")
            except Exception:
                pass
        
        def select_all():
            try:
                if isinstance(widget, (ctk.CTkEntry, tk.Entry)):
                    widget.select_range(0, tk.END)
                elif isinstance(widget, (ctk.CTkTextbox, tk.Text)):
                    widget.tag_add(tk.SEL, "1.0", tk.END)
                    widget.mark_set(tk.INSERT, "1.0")
                    widget.see(tk.INSERT)
            except Exception:
                pass
        
        if isinstance(widget, (ctk.CTkEntry, tk.Entry, ctk.CTkTextbox, tk.Text)):
            widget.bind("<Button-3>", show_context_menu)
            widget.bind("<Control-v>", lambda e: paste_text())
