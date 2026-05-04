import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import requests
import time
import threading
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

SITES = {
    "GitHub": "https://github.com/{}",
    "Twitter": "https://twitter.com/{}",
    "Instagram": "https://www.instagram.com/{}/",
    "Reddit": "https://www.reddit.com/user/{}",
    "YouTube": "https://www.youtube.com/@{}",
    "Twitch": "https://www.twitch.tv/{}",
    "TikTok": "https://www.tiktok.com/@{}",
    "Telegram": "https://t.me/{}",
    "Pinterest": "https://www.pinterest.com/{}/",
    "Spotify": "https://open.spotify.com/user/{}",
    "Medium": "https://medium.com/@{}",
    "Dev.to": "https://dev.to/{}",
    "Hashnode": "https://hashnode.com/@{}",
    "Keybase": "https://keybase.io/{}",
    "Flickr": "https://www.flickr.com/people/{}/",
    "Dribbble": "https://dribbble.com/{}",
    "Behance": "https://www.behance.net/{}",
    "VK": "https://vk.com/{}",
    "Ok": "https://ok.ru/{}",
    "Facebook": "https://www.facebook.com/{}",
    "LinkedIn": "https://www.linkedin.com/in/{}",
    "Vimeo": "https://vimeo.com/{}",
    "SoundCloud": "https://soundcloud.com/{}",
    "Mixcloud": "https://www.mixcloud.com/{}/",
    "Codecademy": "https://www.codecademy.com/profiles/{}",
    "HackerNews": "https://news.ycombinator.com/user?id={}",
    "Patreon": "https://www.patreon.com/{}",
    "Bitbucket": "https://bitbucket.org/{}/",
    "GitLab": "https://gitlab.com/{}",
    "Replit": "https://replit.com/@{}",
    "Gravatar": "https://en.gravatar.com/{}",
    "ProductHunt": "https://www.producthunt.com/@{}",
    "AngelList": "https://angel.co/u/{}",
    "Steam": "https://steamcommunity.com/id/{}",
    "Chess": "https://www.chess.com/member/{}",
    "BoardGameGeek": "https://boardgamegeek.com/user/{}",
    "Duolingo": "https://www.duolingo.com/profile/{}",
    "Strava": "https://www.strava.com/athletes/{}",
}

class SherlockGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("FDregs - Search Username")
        self.root.geometry("900x600")
        self.root.resizable(True, True)
        
        self.setup_styles()
        
        self.username = tk.StringVar()
        self.timeout = tk.IntVar(value=10)
        self.workers = tk.IntVar(value=15)
        self.searching = False
        self.results = []
        self.last_username = ""
        
        self.create_widgets()
        self.setup_handlers()

    def setup_styles(self):
        self.colors = {
            'bg': '#2b2b2b',
            'fg': '#ffffff',
            'accent': '#61afef',
            'success': '#98c379',
            'error': '#e06c75',
            'warning': '#e5c07b',
            'info': '#56b6c2'
        }
        
        self.root.configure(bg=self.colors['bg'])
        
    def create_widgets(self):
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.create_settings_panel(main_frame)
        self.create_log_panel(main_frame)
        self.create_status_panel(main_frame)
        
    def create_settings_panel(self, parent):
        settings_frame = ttk.LabelFrame(parent, text="Settings", padding=10)
        settings_frame.pack(fill=tk.X, pady=(0, 10))
        
        row1 = ttk.Frame(settings_frame)
        row1.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(row1, text="Username:").pack(side=tk.LEFT, padx=(0, 5))
        username_entry = ttk.Entry(row1, textvariable=self.username, width=30, font=('Arial', 11))
        username_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        search_btn = tk.Button(row1, text="START SEARCH", command=self.start_search,
                              bg=self.colors['accent'], fg='white', font=('Arial', 10, 'bold'),
                              padx=20, pady=5, cursor='hand2')
        search_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.stop_btn = tk.Button(row1, text="STOP", command=self.stop_search,
                                 bg=self.colors['error'], fg='white', font=('Arial', 10, 'bold'),
                                 padx=20, pady=5, cursor='hand2', state='disabled')
        self.stop_btn.pack(side=tk.LEFT)
        
        row2 = ttk.Frame(settings_frame)
        row2.pack(fill=tk.X)
        
        ttk.Label(row2, text="Timeout (sec):").pack(side=tk.LEFT, padx=(0, 5))
        timeout_spin = ttk.Spinbox(row2, from_=1, to=30, textvariable=self.timeout, width=5)
        timeout_spin.pack(side=tk.LEFT, padx=(0, 15))
        
        ttk.Label(row2, text="Threads:").pack(side=tk.LEFT, padx=(0, 5))
        workers_spin = ttk.Spinbox(row2, from_=1, to=50, textvariable=self.workers, width=5)
        workers_spin.pack(side=tk.LEFT, padx=(0, 15))
        
    def create_log_panel(self, parent):
        log_frame = ttk.Frame(parent)
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(log_frame, text="Search log:", font=('Arial', 11, 'bold')).pack(anchor=tk.W, pady=(0, 5))
        
        self.log_text = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD,
                                                   bg='#1e1e1e', fg='#d4d4d4',
                                                   font=('Consolas', 10))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        self.log_text.tag_config('success', foreground=self.colors['success'])
        self.log_text.tag_config('error', foreground=self.colors['error'])
        self.log_text.tag_config('info', foreground=self.colors['info'])
        self.log_text.tag_config('warning', foreground=self.colors['warning'])
        
    def create_status_panel(self, parent):
        status_frame = ttk.Frame(parent)
        status_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.status_label = ttk.Label(status_frame, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.progress_bar = ttk.Progressbar(status_frame, mode='determinate', length=200)
        self.progress_bar.pack(side=tk.RIGHT, padx=(10, 0))
        
        self.progress_label = ttk.Label(status_frame, text="0/0")
        self.progress_label.pack(side=tk.RIGHT)
        
    def setup_handlers(self):
        self.root.bind('<Return>', lambda e: self.start_search())
        self.root.bind('<Control-c>', lambda e: self.stop_search())
        
    def log_message(self, message, tag='info'):
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_msg = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, formatted_msg, tag)
        self.log_text.see(tk.END)
        self.root.update_idletasks()
        
    def update_status(self, message, progress=None, total=None):
        self.status_label.config(text=message)
        
        if progress is not None and total is not None:
            self.progress_bar['maximum'] = total
            self.progress_bar['value'] = progress
            self.progress_label.config(text=f"{progress}/{total}")
        elif progress is not None:
            self.progress_bar['value'] = progress
            
        self.root.update_idletasks()
        
    def check_site(self, site_name, url_template, username):
        url = url_template.format(username)
        
        try:
            session = requests.Session()
            session.headers.update({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            
            response = session.get(url, timeout=self.timeout.get(), allow_redirects=True)
            
            if response.status_code == 200:
                error_indicators = ['not found', "doesn't exist", 'page not found', 
                                   'user not found', 'profile not found']
                if any(indicator in response.text.lower() for indicator in error_indicators):
                    return (site_name, url, "NOT FOUND")
                return (site_name, url, "FOUND")
            elif response.status_code == 404:
                return (site_name, url, "NOT FOUND")
            else:
                if any(indicator in response.url.lower() for indicator in ['notfound', '404']):
                    return (site_name, url, "NOT FOUND")
                return (site_name, url, "FOUND")
                
        except Exception:
            return (site_name, url, "ERROR")
            
    def clear_log(self):
        self.log_text.delete(1.0, tk.END)
        self.results = []
        
    def search_username(self):
        username = self.username.get().strip()
        
        if not username:
            self.log_message("Error: enter username", 'error')
            self.searching = False
            self.update_status("Error: enter username")
            return
            
        if username != self.last_username:
            self.clear_log()
            self.last_username = username
            
        self.log_message(f"Starting search for username: {username}", 'info')
        self.log_message(f"Total sites to check: {len(SITES)}", 'info')
        self.log_message("-" * 60, 'info')
        
        results = []
        completed = 0
        total = len(SITES)
        
        with ThreadPoolExecutor(max_workers=self.workers.get()) as executor:
            future_to_site = {
                executor.submit(self.check_site, site_name, url_template, username): site_name
                for site_name, url_template in SITES.items()
            }
            
            for future in as_completed(future_to_site):
                if not self.searching:
                    self.log_message("Search stopped by user", 'warning')
                    break
                    
                completed += 1
                result = future.result()
                
                if result:
                    results.append(result)
                    site_name, url, status = result
                    
                    if status == "FOUND":
                        self.log_message(f"[FOUND] {site_name}: {url}", 'success')
                    elif status == "NOT FOUND":
                        self.log_message(f"[NOT FOUND] {site_name}", 'error')
                    else:
                        self.log_message(f"[ERROR] {site_name}: {url}", 'warning')
                
                self.update_status(f"Searching... {completed}/{total}", completed, total)
        
        self.results = results
        
        if self.searching:
            found_count = len([r for r in results if r[2] == "FOUND"])
            error_count = len([r for r in results if r[2] == "ERROR"])
            
            self.log_message("-" * 60, 'info')
            self.log_message(f"Search completed!", 'success')
            self.log_message(f"Accounts found: {found_count}/{total}", 'info')
            self.log_message(f"Errors: {error_count}", 'warning')
            self.log_message(f"Execution time: {time.time() - self.search_start_time:.2f} sec", 'info')
            self.log_message("-" * 60, 'info')
            
            self.update_status(f"Ready. Found: {found_count}/{total}")
            
            if found_count > 0:
                messagebox.showinfo("Search Complete", 
                                   f"Found {found_count} accounts for username '{username}'")
        else:
            self.update_status("Search stopped")
        
        self.searching = False
        self.stop_btn.config(state='disabled')
        self.progress_bar['value'] = 0
        
    def start_search(self):
        if self.searching:
            messagebox.showwarning("Warning", "Search is already running!")
            return
            
        self.searching = True
        self.search_start_time = time.time()
        self.stop_btn.config(state='normal')
        
        search_thread = threading.Thread(target=self.search_username, daemon=True)
        search_thread.start()
        
    def stop_search(self):
        if self.searching:
            self.searching = False
            self.log_message("Stopping search", 'warning')

def main():
    root = tk.Tk()
    app = SherlockGUI(root)
    
    style = ttk.Style()
    style.theme_use('clam')
    style.configure('TLabel', background='#2b2b2b', foreground='#ffffff')
    style.configure('TFrame', background='#2b2b2b')
    style.configure('TLabelframe', background='#2b2b2b', foreground='#ffffff')
    style.configure('TLabelframe.Label', background='#2b2b2b', foreground='#ffffff')
    style.configure('TButton', background='#3c3c3c', foreground='#ffffff')
    
    root.mainloop()

if __name__ == "__main__":
    main()