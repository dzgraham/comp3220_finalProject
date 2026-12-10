import customtkinter as ctk
from gui import service as sv

class OptionsPanel(ctk.CTkFrame):
    def __init__(self, master, on_run, on_benchmark, on_clear):
        super().__init__(master)
                       
        choices = sv.get_choices()   
        self.majors = choices["majors"]
        self.tracks = {"None": None, **choices["tracks"]}
        self.math_tracks ={"None": None, **choices["math_tracks"]  } 
        
        self.on_run = on_run
        self.on_benchmark = on_benchmark
        self.on_clear = on_clear
        
        self.dropdown_row()
        self.row_buttons()
        
    def dropdown_row(self):
        bold = ctk.CTkFont(weight="bold")
        major_names = list(self.majors)
        track_names = list(self.tracks)
        mtrack_names = list(self.math_tracks)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=1)
        
        ctk.CTkLabel(self, text="Major", font=bold).grid(row=0, column=0, sticky="w", padx=16, pady=(16,4))
        self.major_box = ctk.CTkOptionMenu(self, values=major_names)        
        self.major_box.set(major_names[0])
        self.major_box.grid(row=1, column=0, sticky="ew",padx=16, pady=(0,16))
        
        ctk.CTkLabel(self, text="Computing Track", font=bold).grid(row=0, column=1, sticky="w", padx=16, pady=(16,4))
        self.track_box = ctk.CTkOptionMenu(self, values=track_names)        
        self.track_box.set(track_names[0])
        self.track_box.grid(row=1, column=1, sticky="ew",padx=16, pady=(0,16))
        
        ctk.CTkLabel(self, text="Math field (optional)", font=bold).grid(row=0, column=2, sticky="w", padx=16, pady=(16,4))
        self.mtrack_box = ctk.CTkOptionMenu(self, values=mtrack_names)        
        self.mtrack_box.set(mtrack_names[0])
        self.mtrack_box.grid(row=1, column=2, sticky="ew",padx=16, pady=(0,16))
        
    def row_buttons(self):
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=2, column=0, columnspan=3, sticky="ew", padx=16,pady=(0,16))      
          
        self.csp_btn = ctk.CTkButton(bar, text="Run CSP Planner", command=lambda: self.on_run("csp"))
        self.greedy_btn = ctk.CTkButton(bar, text="Run Greedy Algorithm", command=lambda: self.on_run("greedy"))
        self.benchmark_btn = ctk.CTkButton(bar, text="Run Benchmark Comparison", command=self.on_benchmark)
        self.clear_btn = ctk.CTkButton(bar, text="Clear", command=self.on_clear)
        
        for btn in (self.csp_btn, self.greedy_btn, self.benchmark_btn, self.clear_btn):
            btn.pack(side="left", padx=(0, 8))
            
    def get_values(self):
        return {
            "major": self.majors[self.major_box.get()],
            "track": self.tracks[self.track_box.get()],
            "math_track": self.math_tracks[self.mtrack_box.get()],
        }

    def set_busy(self, busy):
        state = "disabled" if busy else "normal"
        for btn in (self.csp_btn, self.greedy_btn, self.benchmark_btn, self.clear_btn):
            btn.configure(state=state)
        for box in (self.major_box, self.track_box, self.mtrack_box):
            box.configure(state=state)