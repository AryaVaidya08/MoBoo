import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import json
import os

class BookReviewFormatter:
    def __init__(self, root):
        self.root = root
        self.root.title("Book Review Formatter")
        self.root.geometry("1200x800")
        
        # Data storage
        self.books = []
        self.current_index = 0
        self.original_text = ""
        self.file_path = ""
        
        # Create the GUI
        self.create_widgets()
        
        # Load data if checkpoint_40.json exists in current directory
        if os.path.exists("checkpoint_40.json"):
            self.load_file("checkpoint_40.json")
    
    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky="nsew")

        # Allow root and main_frame to expand
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        for col in range(3):
            main_frame.columnconfigure(col, weight=1)
        for r in range(7):  # all rows in main_frame
            main_frame.rowconfigure(r, weight=1 if r == 4 else 0)

        # Title
        title_label = ttk.Label(main_frame, text="Book Review Formatter", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))
        
        # File operations frame
        file_frame = ttk.Frame(main_frame)
        file_frame.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(0, 10))
        
        ttk.Button(file_frame, text="Load JSON File", 
                  command=self.load_file_dialog).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(file_frame, text="Save Current Changes", 
                  command=self.save_current).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(file_frame, text="Save All to File", 
                  command=self.save_all_to_file).pack(side=tk.LEFT, padx=(0, 5))
        
        # Navigation frame
        nav_frame = ttk.Frame(main_frame)
        nav_frame.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(0, 10))
        
        ttk.Button(nav_frame, text="← Previous", 
                  command=self.previous_book).pack(side=tk.LEFT, padx=(0, 5))
        
        self.nav_label = ttk.Label(nav_frame, text="No data loaded", 
                                  font=('Arial', 10, 'bold'))
        self.nav_label.pack(side=tk.LEFT, padx=(10, 10))
        
        ttk.Button(nav_frame, text="Next →", 
                  command=self.next_book).pack(side=tk.LEFT, padx=(5, 0))
        
        ttk.Label(nav_frame, text="Go to book:").pack(side=tk.LEFT, padx=(20, 5))
        self.goto_entry = ttk.Entry(nav_frame, width=5)
        self.goto_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.goto_entry.bind('<Return>', self.goto_book)
        ttk.Button(nav_frame, text="Go", 
                  command=self.goto_book).pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(nav_frame, text="Reset Current", 
                  command=self.reset_current).pack(side=tk.RIGHT, padx=(5, 0))
        
        # Current book title frame
        self.title_frame = ttk.LabelFrame(main_frame, text="Current Book", padding="5")
        self.title_frame.grid(row=3, column=0, columnspan=3, sticky="ew", pady=(0, 10))
        
        self.book_title_label = ttk.Label(self.title_frame, text="No book selected", 
                                         font=('Arial', 12, 'bold'), foreground='white',
                                         background='black')
        self.book_title_label.pack()
        
        # Text comparison frame
        text_frame = ttk.Frame(main_frame)
        text_frame.grid(row=4, column=0, columnspan=3, sticky="nsew", pady=(0, 10))
        text_frame.columnconfigure(0, weight=1)
        text_frame.columnconfigure(1, weight=1)
        text_frame.rowconfigure(1, weight=1)
        
        # Before (Original)
        before_label = ttk.Label(text_frame, text="Before (Original)", 
                               font=('Arial', 12, 'bold'), foreground='red')
        before_label.grid(row=0, column=0, sticky="w", padx=(0, 5))
        self.before_text = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, state=tk.DISABLED)
        self.before_text.grid(row=1, column=0, sticky="nsew", padx=(0, 5))
        
        # After (Edited)
        after_label = ttk.Label(text_frame, text="After (Edited)", 
                              font=('Arial', 12, 'bold'), foreground='green')
        after_label.grid(row=0, column=1, sticky="w", padx=(5, 0))
        self.after_text = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD)
        self.after_text.grid(row=1, column=1, sticky="nsew", padx=(5, 0))
        
        # Character count and status frame
        count_frame = ttk.Frame(main_frame)
        count_frame.grid(row=5, column=0, columnspan=3, sticky="ew", pady=(0, 10))
        
        self.char_count_label = ttk.Label(count_frame, text="Character counts will appear here")
        self.char_count_label.pack(side=tk.LEFT)
        
        self.status_label = ttk.Label(count_frame, text="", foreground='green', 
                                     font=('Arial', 10, 'bold'))
        self.status_label.pack(side=tk.RIGHT)
        
        # Instructions frame
        instructions_frame = ttk.LabelFrame(main_frame, text="Instructions", padding="5")
        instructions_frame.grid(row=6, column=0, columnspan=3, sticky="ew")
        
        instructions_text = """
• Load your JSON file using "Load JSON File" button
• Navigate through books using Previous/Next buttons
• Edit text in the "After" section to fix formatting issues
• Click "Save Current Changes" to save edits for the current book
• Click "Reset Current" to restore original text for current book
• Click "Save All to File" to export the entire cleaned dataset
        """
        
        instructions_label = ttk.Label(instructions_frame, text=instructions_text.strip(), 
                                     justify=tk.LEFT)
        instructions_label.pack(anchor="w")
        
        # Bind text change event
        self.after_text.bind('<KeyRelease>', self.update_char_count)
    
    def load_file_dialog(self):
        file_path = filedialog.askopenfilename(
            title="Select JSON file",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if file_path:
            self.load_file(file_path)
    
    def load_file(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.books = json.load(f)
            
            self.file_path = file_path
            self.current_index = 0
            
            if self.books:
                self.update_display()
                messagebox.showinfo("Success", f"Loaded {len(self.books)} books from {os.path.basename(file_path)}")
            else:
                messagebox.showwarning("Warning", "No books found in the file")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load file: {str(e)}")
    
    def update_display(self):
        if not self.books:
            return
            
        self.status_label.config(text="")
        self.nav_label.config(text=f"Book {self.current_index + 1} of {len(self.books)}")
        
        current_book = self.books[self.current_index]
        book_title = list(current_book.keys())[0]
        book_content = current_book[book_title]
        
        self.book_title_label.config(text=book_title)
        self.original_text = book_content
        
        self.before_text.config(state=tk.NORMAL)
        self.before_text.delete(1.0, tk.END)
        self.before_text.insert(1.0, book_content)
        self.before_text.config(state=tk.DISABLED)
        
        self.after_text.delete(1.0, tk.END)
        self.after_text.insert(1.0, book_content)
        
        self.update_char_count()
    
    def update_char_count(self, event=None):
        if self.original_text:
            original_count = len(self.original_text)
            edited_count = len(self.after_text.get(1.0, tk.END + "-1c"))
            self.char_count_label.config(
                text=f"Original: {original_count} characters | Edited: {edited_count} characters"
            )
    
    def goto_book(self, event=None):
        if not self.books:
            return
        try:
            book_num = int(self.goto_entry.get())
            if 1 <= book_num <= len(self.books):
                self.current_index = book_num - 1
                self.update_display()
                self.goto_entry.delete(0, tk.END)
            else:
                messagebox.showerror("Error", f"Please enter a number between 1 and {len(self.books)}")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number")
    
    def previous_book(self):
        if self.books and self.current_index > 0:
            self.current_index -= 1
            self.update_display()
    
    def next_book(self):
        if self.books and self.current_index < len(self.books) - 1:
            self.current_index += 1
            self.update_display()
    
    def reset_current(self):
        if self.original_text:
            self.after_text.delete(1.0, tk.END)
            self.after_text.insert(1.0, self.original_text)
            self.update_char_count()
    
    def save_current(self):
        if not self.books:
            messagebox.showwarning("Warning", "No data loaded")
            return
            
        edited_text = self.after_text.get(1.0, tk.END + "-1c")
        current_book = self.books[self.current_index]
        book_title = list(current_book.keys())[0]
        self.books[self.current_index] = {book_title: edited_text}
        
        self.status_label.config(text="Changes saved")
        self.root.after(3000, lambda: self.status_label.config(text=""))
    
    def save_all_to_file(self):
        if not self.books:
            messagebox.showwarning("Warning", "No data to save")
            return
            
        self.save_current()
        
        file_path = filedialog.asksaveasfilename(
            title="Save cleaned data as",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(self.books, f, indent=2, ensure_ascii=False)
                
                messagebox.showinfo("Success", f"All data saved to {os.path.basename(file_path)}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {str(e)}")

def main():
    root = tk.Tk()
    app = BookReviewFormatter(root)
    root.mainloop()

if __name__ == "__main__":
    main()
