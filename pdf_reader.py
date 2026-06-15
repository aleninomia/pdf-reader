#!/usr/bin/env python3
"""
Aplicativo de Leitura de PDF
Um leitor de PDF simples com interface gráfica
"""

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from PyPDF2 import PdfReader
import os


class PDFReaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Leitor de PDF")
        self.root.geometry("800x600")
        
        self.current_pdf = None
        self.current_page = 0
        self.total_pages = 0
        
        self.setup_ui()
    
    def setup_ui(self):
        # Frame superior para botões
        top_frame = tk.Frame(self.root)
        top_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Botão para abrir PDF
        self.open_btn = tk.Button(
            top_frame, 
            text="📂 Abrir PDF", 
            command=self.open_pdf,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=5
        )
        self.open_btn.pack(side=tk.LEFT, padx=5)
        
        # Label para mostrar o arquivo atual
        self.file_label = tk.Label(
            top_frame, 
            text="Nenhum arquivo aberto", 
            font=("Arial", 9),
            fg="gray"
        )
        self.file_label.pack(side=tk.LEFT, padx=10)
        
        # Frame para navegação de páginas
        nav_frame = tk.Frame(self.root)
        nav_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Botão página anterior
        self.prev_btn = tk.Button(
            nav_frame, 
            text="◀ Anterior", 
            command=self.previous_page,
            state=tk.DISABLED
        )
        self.prev_btn.pack(side=tk.LEFT, padx=5)
        
        # Label da página atual
        self.page_label = tk.Label(
            nav_frame, 
            text="Página: 0 / 0", 
            font=("Arial", 10)
        )
        self.page_label.pack(side=tk.LEFT, padx=10)
        
        # Botão próxima página
        self.next_btn = tk.Button(
            nav_frame, 
            text="Próxima ▶", 
            command=self.next_page,
            state=tk.DISABLED
        )
        self.next_btn.pack(side=tk.LEFT, padx=5)
        
        # Entrada para ir para página específica
        self.page_entry = tk.Entry(nav_frame, width=5)
        self.page_entry.pack(side=tk.LEFT, padx=10)
        self.page_entry.bind('<Return>', lambda e: self.go_to_page())
        
        go_btn = tk.Button(
            nav_frame, 
            text="Ir", 
            command=self.go_to_page
        )
        go_btn.pack(side=tk.LEFT, padx=5)
        
        # Área de texto para exibir o conteúdo
        self.text_area = scrolledtext.ScrolledText(
            self.root, 
            wrap=tk.WORD, 
            font=("Arial", 11),
            padx=20,
            pady=20,
            bg="#f9f9f9"
        )
        self.text_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Frame inferior para informações
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.info_label = tk.Label(
            bottom_frame, 
            text="", 
            font=("Arial", 9),
            fg="blue",
            anchor=tk.W
        )
        self.info_label.pack(fill=tk.X)
    
    def open_pdf(self):
        file_path = filedialog.askopenfilename(
            title="Selecionar arquivo PDF",
            filetypes=[("Arquivos PDF", "*.pdf"), ("Todos os arquivos", "*.*")]
        )
        
        if file_path:
            try:
                self.current_pdf = PdfReader(file_path)
                self.total_pages = len(self.current_pdf.pages)
                self.current_page = 0
                
                # Atualizar UI
                filename = os.path.basename(file_path)
                self.file_label.config(text=f"📄 {filename}")
                self.page_label.config(text=f"Página: 1 / {self.total_pages}")
                
                # Habilitar botões de navegação
                self.prev_btn.config(state=tk.NORMAL)
                self.next_btn.config(state=tk.NORMAL if self.total_pages > 1 else tk.DISABLED)
                
                # Exibir primeira página
                self.display_page(0)
                
                # Informações do PDF
                info = f"Páginas: {self.total_pages}"
                if self.current_pdf.metadata:
                    if '/Title' in self.current_pdf.metadata:
                        info += f" | Título: {self.current_pdf.metadata['/Title']}"
                    if '/Author' in self.current_pdf.metadata:
                        info += f" | Autor: {self.current_pdf.metadata['/Author']}"
                self.info_label.config(text=info)
                
            except Exception as e:
                messagebox.showerror("Erro", f"Não foi possível abrir o PDF:\n{str(e)}")
                self.current_pdf = None
    
    def display_page(self, page_num):
        if not self.current_pdf or page_num < 0 or page_num >= self.total_pages:
            return
        
        try:
            page = self.current_pdf.pages[page_num]
            text = page.extract_text()
            
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, text)
            
            self.current_page = page_num
            self.page_label.config(text=f"Página: {page_num + 1} / {self.total_pages}")
            
            # Atualizar estado dos botões
            self.prev_btn.config(state=tk.NORMAL if page_num > 0 else tk.DISABLED)
            self.next_btn.config(state=tk.NORMAL if page_num < self.total_pages - 1 else tk.DISABLED)
            
        except Exception as e:
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, f"Erro ao ler página: {str(e)}")
    
    def previous_page(self):
        if self.current_page > 0:
            self.display_page(self.current_page - 1)
    
    def next_page(self):
        if self.current_page < self.total_pages - 1:
            self.display_page(self.current_page + 1)
    
    def go_to_page(self):
        try:
            page_num = int(self.page_entry.get()) - 1
            if 0 <= page_num < self.total_pages:
                self.display_page(page_num)
                self.page_entry.delete(0, tk.END)
            else:
                messagebox.showwarning("Atenção", f"Digite um número entre 1 e {self.total_pages}")
        except ValueError:
            messagebox.showwarning("Atenção", "Digite um número válido")


def main():
    root = tk.Tk()
    app = PDFReaderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
