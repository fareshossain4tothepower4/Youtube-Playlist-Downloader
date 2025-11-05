import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
import re
from datetime import datetime
try:
    from yt_dlp import YoutubeDL
    YT_DLP_AVAILABLE = True
except ImportError:
    YT_DLP_AVAILABLE = False

class YouTubePlaylistDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube Playlist Downloader")
        self.root.geometry("900x700")
        self.root.configure(bg="#1a1a2e")
        
        # Check if yt-dlp is available
        if not YT_DLP_AVAILABLE:
            self.show_installation_guide()
            return
        
        # Variables
        self.download_path = os.path.join(os.path.expanduser("~"), "Downloads", "YouTube")
        self.is_downloading = False
        self.current_download = None
        
        # Create download directory
        os.makedirs(self.download_path, exist_ok=True)
        
        self.create_widgets()
    
    def show_installation_guide(self):
        """Show installation instructions if yt-dlp is not installed"""
        frame = tk.Frame(self.root, bg="#1a1a2e")
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(frame, text="⚠️ Required Package Not Installed", 
                font=("Papyrus", 16, "bold"), bg="#1a1a2e", fg="#ff6b6b").pack(pady=20)
        
        tk.Label(frame, text="This application requires 'yt-dlp' to be installed.", 
                font=("Papyrus", 12), bg="#1a1a2e", fg="white").pack(pady=10)
        
        tk.Label(frame, text="Please run this command in your terminal:", 
                font=("Papyrus", 11), bg="#1a1a2e", fg="#feca57").pack(pady=10)
        
        cmd_frame = tk.Frame(frame, bg="#0f3460", relief=tk.RIDGE, bd=2)
        cmd_frame.pack(pady=10, padx=20, fill=tk.X)
        
        cmd_text = tk.Text(cmd_frame, height=1, font=("Courier", 11), bg="#0f3460", 
                          fg="#00ff00", bd=0, wrap=tk.NONE)
        cmd_text.pack(padx=10, pady=10, fill=tk.X)
        cmd_text.insert("1.0", "pip install yt-dlp")
        cmd_text.config(state=tk.DISABLED)
        
        tk.Label(frame, text="After installation, restart this application.", 
                font=("Papyrus", 10), bg="#1a1a2e", fg="#95afc0").pack(pady=20)
        
        tk.Button(frame, text="Close", command=self.root.quit,
                 bg="#ff6b6b", fg="white", font=("Papyrus", 11, "bold"),
                 padx=30, pady=10, relief=tk.FLAT).pack(pady=10)
    
    def create_widgets(self):
        """Create the main UI"""
        # Header
        header = tk.Frame(self.root, bg="#16213e", height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="🎥 YouTube Playlist Downloader", 
                font=("Papyrus", 20, "bold"), bg="#16213e", fg="#00d9ff").pack(pady=25)
        
        # Main container
        main_container = tk.Frame(self.root, bg="#1a1a2e")
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # URL Input Section
        url_frame = tk.LabelFrame(main_container, text="  Playlist URL  ", 
                                 font=("Papyrus", 11, "bold"), bg="#0f3460", 
                                 fg="#00d9ff", relief=tk.RIDGE, bd=2)
        url_frame.pack(fill=tk.X, pady=(0, 15))
        
        url_inner = tk.Frame(url_frame, bg="#0f3460")
        url_inner.pack(fill=tk.X, padx=15, pady=15)
        
        tk.Label(url_inner, text="Playlist/Video URL:", font=("Papyrus", 10), 
                bg="#0f3460", fg="white").pack(anchor=tk.W, pady=(0, 5))
        
        self.url_entry = tk.Entry(url_inner, font=("Papyrus", 11), bg="#1a1a2e", 
                                  fg="white", insertbackground="white", relief=tk.FLAT)
        self.url_entry.pack(fill=tk.X, ipady=8)
        self.url_entry.insert(0, "Paste YouTube playlist or video URL here...")
        self.url_entry.bind("<FocusIn>", self.clear_placeholder)
        self.url_entry.bind("<FocusOut>", self.restore_placeholder)
        self.url_entry.config(fg="#95afc0")
        
        # Options Section
        options_frame = tk.LabelFrame(main_container, text="  Download Options  ", 
                                     font=("Papyrus", 11, "bold"), bg="#0f3460", 
                                     fg="#00d9ff", relief=tk.RIDGE, bd=2)
        options_frame.pack(fill=tk.X, pady=(0, 15))
        
        options_inner = tk.Frame(options_frame, bg="#0f3460")
        options_inner.pack(fill=tk.X, padx=15, pady=15)
        
        # Resolution Selection
        res_frame = tk.Frame(options_inner, bg="#0f3460")
        res_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(res_frame, text="Video Quality:", font=("Papyrus", 10, "bold"), 
                bg="#0f3460", fg="white", width=20, anchor=tk.W).pack(side=tk.LEFT, padx=(0, 10))
        
        self.resolution_var = tk.StringVar(value="1080p")
        resolutions = ["2160p (4K)", "1440p (2K)", "1080p (Full HD)", "720p (HD)", 
                      "480p", "360p", "Audio Only (MP3)"]
        
        res_combo = ttk.Combobox(res_frame, textvariable=self.resolution_var, 
                                values=resolutions, state="readonly", 
                                font=("Papyrus", 10), width=25)
        res_combo.pack(side=tk.LEFT)
        res_combo.set("1080p (Full HD)")
        
        # Download Path
        path_frame = tk.Frame(options_inner, bg="#0f3460")
        path_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(path_frame, text="Save Location:", font=("Papyrus", 10, "bold"), 
                bg="#0f3460", fg="white", width=20, anchor=tk.W).pack(side=tk.LEFT, padx=(0, 10))
        
        self.path_label = tk.Label(path_frame, text=self.download_path, 
                                   font=("Papyrus", 9), bg="#1a1a2e", fg="#95afc0", 
                                   anchor=tk.W, relief=tk.FLAT, padx=10, pady=5)
        self.path_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        tk.Button(path_frame, text="📁 Change", command=self.change_path,
                 bg="#00d9ff", fg="#1a1a2e", font=("Papyrus", 9, "bold"),
                 relief=tk.FLAT, padx=15, pady=5).pack(side=tk.LEFT)
        
        # Download Type
        type_frame = tk.Frame(options_inner, bg="#0f3460")
        type_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(type_frame, text="Download Mode:", font=("Papyrus", 10, "bold"), 
                bg="#0f3460", fg="white", width=20, anchor=tk.W).pack(side=tk.LEFT, padx=(0, 10))
        
        self.download_type = tk.StringVar(value="playlist")
        
        tk.Radiobutton(type_frame, text="Entire Playlist", variable=self.download_type, 
                      value="playlist", bg="#0f3460", fg="white", 
                      selectcolor="#1a1a2e", font=("Papyrus", 9),
                      activebackground="#0f3460", activeforeground="white").pack(side=tk.LEFT, padx=10)
        
        tk.Radiobutton(type_frame, text="Single Video Only", variable=self.download_type, 
                      value="single", bg="#0f3460", fg="white", 
                      selectcolor="#1a1a2e", font=("Papyrus", 9),
                      activebackground="#0f3460", activeforeground="white").pack(side=tk.LEFT, padx=10)
        
        # Action Buttons
        btn_frame = tk.Frame(main_container, bg="#1a1a2e")
        btn_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.download_btn = tk.Button(btn_frame, text="⬇️ Start Download", 
                                      command=self.start_download,
                                      bg="#00d9ff", fg="#1a1a2e", 
                                      font=("Papyrus", 12, "bold"),
                                      relief=tk.FLAT, padx=30, pady=12,
                                      cursor="hand2")
        self.download_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = tk.Button(btn_frame, text="⏹️ Stop", 
                                 command=self.stop_download,
                                 bg="#ff6b6b", fg="white", 
                                 font=("Papyrus", 12, "bold"),
                                 relief=tk.FLAT, padx=30, pady=12,
                                 state=tk.DISABLED, cursor="hand2")
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="📂 Open Folder", 
                 command=self.open_download_folder,
                 bg="#48dbfb", fg="#1a1a2e", 
                 font=("Papyrus", 12, "bold"),
                 relief=tk.FLAT, padx=30, pady=12,
                 cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="🗑️ Clear Log", 
                 command=self.clear_log,
                 bg="#95afc0", fg="#1a1a2e", 
                 font=("Papyrus", 12, "bold"),
                 relief=tk.FLAT, padx=30, pady=12,
                 cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        # Progress Section
        progress_frame = tk.LabelFrame(main_container, text="  Download Progress  ", 
                                      font=("Papyrus", 11, "bold"), bg="#0f3460", 
                                      fg="#00d9ff", relief=tk.RIDGE, bd=2)
        progress_frame.pack(fill=tk.BOTH, expand=True)
        
        progress_inner = tk.Frame(progress_frame, bg="#0f3460")
        progress_inner.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Current file label
        self.current_file_label = tk.Label(progress_inner, text="Ready to download", 
                                          font=("Papyrus", 10), bg="#0f3460", 
                                          fg="#feca57", anchor=tk.W)
        self.current_file_label.pack(fill=tk.X, pady=(0, 5))
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(progress_inner, mode='determinate', 
                                           length=400, style="Custom.Horizontal.TProgressbar")
        self.progress_bar.pack(fill=tk.X, pady=(0, 10))
        
        # Configure progress bar style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Custom.Horizontal.TProgressbar", 
                       troughcolor='#1a1a2e', 
                       background='#00d9ff',
                       bordercolor='#0f3460',
                       lightcolor='#00d9ff',
                       darkcolor='#00d9ff')
        
        # Log area
        log_frame = tk.Frame(progress_inner, bg="#1a1a2e", relief=tk.SUNKEN, bd=2)
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, font=("Courier", 9), 
                                                  bg="#1a1a2e", fg="#00ff00", 
                                                  insertbackground="white",
                                                  relief=tk.FLAT, wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Status bar
        status_bar = tk.Frame(self.root, bg="#16213e", height=30)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        status_bar.pack_propagate(False)
        
        self.status_label = tk.Label(status_bar, text="Ready", 
                                     font=("Papyrus", 9), bg="#16213e", 
                                     fg="#95afc0", anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        # Add initial log message
        self.log("YouTube Playlist Downloader initialized")
        self.log(f"Default download location: {self.download_path}")
        self.log("Ready to download!")
    
    def clear_placeholder(self, event):
        """Clear placeholder text on focus"""
        if self.url_entry.get() == "Paste YouTube playlist or video URL here...":
            self.url_entry.delete(0, tk.END)
            self.url_entry.config(fg="white")
    
    def restore_placeholder(self, event):
        """Restore placeholder if empty"""
        if not self.url_entry.get():
            self.url_entry.insert(0, "Paste YouTube playlist or video URL here...")
            self.url_entry.config(fg="#95afc0")
    
    def change_path(self):
        """Change download directory"""
        new_path = filedialog.askdirectory(initialdir=self.download_path,
                                          title="Select Download Location")
        if new_path:
            self.download_path = new_path
            self.path_label.config(text=self.download_path)
            self.log(f"Download location changed to: {self.download_path}")
    
    def open_download_folder(self):
        """Open download folder in file explorer"""
        if os.path.exists(self.download_path):
            os.startfile(self.download_path) if os.name == 'nt' else os.system(f'open "{self.download_path}"')
        else:
            messagebox.showwarning("Folder Not Found", "Download folder does not exist yet.")
    
    def clear_log(self):
        """Clear the log text"""
        self.log_text.delete("1.0", tk.END)
        self.log("Log cleared")
    
    def log(self, message):
        """Add message to log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def update_status(self, message):
        """Update status bar"""
        self.status_label.config(text=message)
        self.root.update_idletasks()
    
    def get_resolution_format(self):
        """Get format string for yt-dlp based on resolution"""
        res = self.resolution_var.get()
        
        if "Audio Only" in res:
            return 'bestaudio/best'
        elif "2160p" in res or "4K" in res:
            return 'bestvideo[height<=2160]+bestaudio/best[height<=2160]'
        elif "1440p" in res or "2K" in res:
            return 'bestvideo[height<=1440]+bestaudio/best[height<=1440]'
        elif "1080p" in res:
            return 'bestvideo[height<=1080]+bestaudio/best[height<=1080]'
        elif "720p" in res:
            return 'bestvideo[height<=720]+bestaudio/best[height<=720]'
        elif "480p" in res:
            return 'bestvideo[height<=480]+bestaudio/best[height<=480]'
        elif "360p" in res:
            return 'bestvideo[height<=360]+bestaudio/best[height<=360]'
        else:
            return 'best'
    
    def progress_hook(self, d):
        """Update progress during download"""
        if d['status'] == 'downloading':
            try:
                # Extract filename
                filename = os.path.basename(d.get('filename', 'Unknown'))
                
                # Update current file
                self.current_file_label.config(text=f"Downloading: {filename}")
                
                # Update progress bar
                if 'total_bytes' in d:
                    percent = (d['downloaded_bytes'] / d['total_bytes']) * 100
                    self.progress_bar['value'] = percent
                elif 'total_bytes_estimate' in d:
                    percent = (d['downloaded_bytes'] / d['total_bytes_estimate']) * 100
                    self.progress_bar['value'] = percent
                
                # Update status
                speed = d.get('speed', 0)
                if speed:
                    speed_mb = speed / 1024 / 1024
                    eta = d.get('eta', 0)
                    self.update_status(f"Downloading at {speed_mb:.2f} MB/s - ETA: {eta}s")
                
            except Exception as e:
                pass
        
        elif d['status'] == 'finished':
            self.log(f"✓ Downloaded: {os.path.basename(d.get('filename', 'file'))}")
            self.current_file_label.config(text="Processing...")
            self.progress_bar['value'] = 100
    
    def download_videos(self, url):
        """Download videos using yt-dlp"""
        try:
            # Configure yt-dlp options
            format_str = self.get_resolution_format()
            
            ydl_opts = {
                'format': format_str,
                'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
                'progress_hooks': [self.progress_hook],
                'noplaylist': self.download_type.get() == 'single',
                'quiet': False,
                'no_warnings': False,
            }
            
            # Add audio extraction if audio only
            if "Audio Only" in self.resolution_var.get():
                ydl_opts['postprocessors'] = [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }]
                ydl_opts['format'] = 'bestaudio/best'
            else:
                # Merge video and audio
                ydl_opts['merge_output_format'] = 'mp4'
            
            self.log(f"Starting download from: {url}")
            self.log(f"Quality: {self.resolution_var.get()}")
            self.log(f"Mode: {'Playlist' if self.download_type.get() == 'playlist' else 'Single Video'}")
            self.log("=" * 50)
            
            # Download with yt-dlp
            with YoutubeDL(ydl_opts) as ydl:
                self.current_download = ydl
                info = ydl.extract_info(url, download=True)
                
                # Log completion
                if 'entries' in info:  # Playlist
                    video_count = len(info['entries'])
                    self.log("=" * 50)
                    self.log(f"✓ Successfully downloaded {video_count} videos!")
                else:  # Single video
                    self.log("=" * 50)
                    self.log(f"✓ Successfully downloaded: {info.get('title', 'video')}")
            
            self.current_file_label.config(text="Download completed!")
            self.update_status("Download completed successfully")
            self.progress_bar['value'] = 0
            
            messagebox.showinfo("Success", "Download completed successfully!")
            
        except Exception as e:
            self.log(f"✗ Error: {str(e)}")
            self.update_status("Download failed")
            messagebox.showerror("Download Error", f"An error occurred:\n{str(e)}")
        
        finally:
            self.is_downloading = False
            self.current_download = None
            self.download_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
    
    def start_download(self):
        """Start download process"""
        url = self.url_entry.get().strip()
        
        # Validate URL
        if not url or url == "Paste YouTube playlist or video URL here...":
            messagebox.showwarning("No URL", "Please enter a YouTube URL")
            return
        
        if "youtube.com" not in url and "youtu.be" not in url:
            messagebox.showwarning("Invalid URL", "Please enter a valid YouTube URL")
            return
        
        if self.is_downloading:
            messagebox.showinfo("Already Downloading", "A download is already in progress")
            return
        
        # Start download in separate thread
        self.is_downloading = True
        self.download_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.update_status("Starting download...")
        
        thread = threading.Thread(target=self.download_videos, args=(url,), daemon=True)
        thread.start()
    
    def stop_download(self):
        """Stop current download"""
        if self.is_downloading and self.current_download:
            self.is_downloading = False
            self.log("✗ Download stopped by user")
            self.update_status("Download stopped")
            self.current_file_label.config(text="Download stopped")
            self.download_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
            self.progress_bar['value'] = 0
            messagebox.showinfo("Stopped", "Download has been stopped")

if __name__ == "__main__":
    root = tk.Tk()
    app = YouTubePlaylistDownloader(root)
    root.mainloop()