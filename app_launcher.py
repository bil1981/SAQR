"""
Lanceur d'application SIEM Dashboard avec configuration BD intégrée.
"""

import sys
import os
import subprocess
from pathlib import Path
from threading import Thread

# Importer tkinter pour l'interface
try:
    import tkinter as tk
    from tkinter import messagebox, simpledialog
except ImportError:
    print("Erreur: tkinter non disponible")
    sys.exit(1)

class SIEMConfigApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SIEM Dashboard - Configuration")
        self.root.geometry("600x400")
        
        # Vérifier la configuration
        self.check_config()
    
    def check_config(self):
        """Vérifie si la configuration BD existe."""
        app_dir = Path(__file__).parent
        env_file = app_dir / ".env"
        
        if not env_file.exists():
            self.show_config_wizard()
        else:
            self.show_main_menu()
    
    def show_config_wizard(self):
        """Affiche l'assistant de configuration."""
        # Nettoyer la fenêtre
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Titre
        title = tk.Label(self.root, text="Configuration Base de Données", 
                        font=("Arial", 16, "bold"))
        title.pack(pady=20)
        
        # Frame pour les entrées
        frame = tk.Frame(self.root)
        frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        
        self.config_entries = {}
        defaults = {
            "DB_HOST": "localhost",
            "DB_PORT": "5432",
            "DB_NAME": "db_poc_sakar",
            "DB_USER": "postgres",
            "DB_PASSWORD": ""
        }
        
        for key, default in defaults.items():
            label = tk.Label(frame, text=f"{key}:")
            label.pack(anchor=tk.W, pady=5)
            
            entry = tk.Entry(frame, width=50)
            entry.insert(0, default)
            entry.pack(anchor=tk.W, pady=5)
            
            if key == "DB_PASSWORD":
                entry.config(show="*")
            
            self.config_entries[key] = entry
        
        # Boutons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Tester la connexion", 
                 command=self.test_db_connection,
                 bg="#28a745", fg="white", width=20).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Démarrer l'application", 
                 command=self.save_and_launch,
                 bg="#0d6efd", fg="white", width=20).pack(side=tk.LEFT, padx=5)
    
    def test_db_connection(self):
        """Teste la connexion à PostgreSQL."""
        try:
            import psycopg2
            
            config = {k: v.get() for k, v in self.config_entries.items()}
            conn = psycopg2.connect(
                host=config["DB_HOST"],
                port=config["DB_PORT"],
                dbname=config["DB_NAME"],
                user=config["DB_USER"],
                password=config["DB_PASSWORD"]
            )
            conn.close()
            messagebox.showinfo("Succès", "✓ Connexion à la base de données réussie!")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur de connexion:\n{str(e)}")
    
    def save_and_launch(self):
        """Sauvegarde la config et lance l'application."""
        app_dir = Path(__file__).parent
        env_file = app_dir / ".env"
        
        # Sauvegarder le .env
        with open(env_file, 'w') as f:
            f.write("# Configuration SIEM Dashboard\n")
            f.write("FLASK_ENV=production\n")
            f.write("FLASK_DEBUG=0\n\n")
            f.write("# PostgreSQL\n")
            
            for key, entry in self.config_entries.items():
                f.write(f"{key}={entry.get()}\n")
        
        messagebox.showinfo("Configuration", "Configuration sauvegardée!")
        
        # Lancer l'application
        self.launch_app()
    
    def show_main_menu(self):
        """Affiche le menu principal."""
        for widget in self.root.winfo_children():
            widget.destroy()
        
        title = tk.Label(self.root, text="SIEM Dashboard", 
                        font=("Arial", 20, "bold"))
        title.pack(pady=30)
        
        info = tk.Label(self.root, text="Configuration trouvée. Démarrage en cours...",
                       font=("Arial", 12))
        info.pack(pady=20)
        
        # Lancer l'application
        self.root.after(1000, self.launch_app)
    
    def launch_app(self):
        """Lance l'application Flask."""
        try:
            # Importer et lancer l'app Flask
            from main import app
            
            # Ouvrir le navigateur
            import webbrowser
            import time
            
            def run_flask():
                app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
            
            # Lancer Flask en thread
            flask_thread = Thread(target=run_flask, daemon=True)
            flask_thread.start()
            
            # Attendre le démarrage et ouvrir le navigateur
            time.sleep(2)
            webbrowser.open('http://localhost:5000')
            
            # Afficher un message
            messagebox.showinfo("SIEM Dashboard", 
                              "Application démarrée!\nLe navigateur va s'ouvrir automatiquement.")
            
            # Garder la fenêtre ouverte
            self.root.mainloop()
        
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur au démarrage:\n{str(e)}")
            sys.exit(1)

if __name__ == "__main__":
    root = tk.Tk()
    app = SIEMConfigApp(root)
    root.mainloop()
