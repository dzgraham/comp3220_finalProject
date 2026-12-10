import customtkinter as ctk
from pathlib import Path
import queue
import threading
from gui.options import OptionsPanel
from gui.results import SemesterCard, parse_sid, ResultsPanel, ALGO_NAMES
from gui import service as sv

ctk.set_default_color_theme(str(Path(__file__).parent / "theme.json"))
ctk.set_appearance_mode("system")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("AI-Based Degree Planner")
        self.geometry("1120x930")
        self.minsize(960, 640)
                
        outer = ctk.CTkFrame(self, fg_color="transparent")
        outer.pack(fill="both", expand=True, padx=24, pady=20)
        outer.grid_columnconfigure(0, weight=1)
        outer.grid_rowconfigure(2, weight=1)
        
        self.build_header(outer)
        self.build_options(outer)
        self.build_plan(outer)
        self.build_results(outer)
        
        self.jobs= queue.Queue()
        self.busy = False
        
    def build_header(self, parent):
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        ctk.CTkLabel(header, text="AI-Based Degree Planner",
                     font=ctk.CTkFont(size=24, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(header, text="Plan three years, six semesters, for first-year Computing students",
                     text_color="gray50").pack(anchor="w")

    def build_options(self, parent):
        self.options = OptionsPanel(parent, on_run=self.run, on_benchmark=self.run_benchmark, on_clear=self.clear)
        self.options.grid(row=1, column=0, sticky="ew", pady=(0,16))
            
    def build_plan(self, parent):
        self.plan = ctk.CTkScrollableFrame(parent, label_text="Degree Plan")
        self.plan.grid_columnconfigure((0, 1, 2, 3, 4, 5), weight=1, uniform="sem")
        self.plan.grid(row=2, column=0, sticky="nsew", pady=(0, 16))
        ctk.CTkLabel(self.plan, text="Degree plan goes here").pack(padx=16, pady=16)
    
    def build_results(self, parent):
        self.results = ResultsPanel(parent)
        self.results.grid(row=3, column=0, sticky="nsew")
        
    def run_in_bg(self, work, on_done, message):
        """Run work() in a thread"""
        self.busy = True
        self.options.set_busy(True)
        self.results.clear(message)
        
        def worker():   # runs in the thread
            try:
                self.jobs.put((on_done, work(), None))
            except Exception as e:
                self.jobs.put((on_done, None, e))
        
        threading.Thread(target=worker, daemon=True).start()
        self.after(100, self.check_jobs)
        
    def check_jobs(self):
        try:
            on_done, result, error = self.jobs.get_nowait()
        except queue.Empty:
            self.after(100, self.check_jobs)   # not finished yet, look again soon
            return
        self.busy = False
        self.options.set_busy(False)
        if error is not None:
            self.results.clear(f"Error: {error}")
        else:
            on_done(result)
    
    def run(self, algo):
        values = self.options.get_values()
        subtitle = f"{ALGO_NAMES[algo]} {self.selection_text()}"
        self.run_in_bg(
            lambda: sv.run_plan(algo, **values),
            lambda result: self.show_run([(algo, result)], subtitle),
            f"Running {ALGO_NAMES[algo]}…")
        
    def run_benchmark(self):
        values = self.options.get_values()
        subtitle = f"Benchmark {self.selection_text()}"
        self.run_in_bg(
            lambda: [(algo, sv.run_plan(algo, **values)) for algo in sv.ALGORITHMS],
            lambda runs: self.show_run(runs, subtitle),
            "Running CSP and Greedy…")
        
    def show_run(self, runs, subtitle):
        self.show_plan(runs[0][1])
        self.results.show(runs, subtitle)
            
    def clear(self):
        for w in self.plan.winfo_children():
            w.destroy()
        self.results.clear()
        
    def show_plan(self, result):
        for w in self.plan.winfo_children():
            w.destroy()
        for col, sid in enumerate(sv.semester_ids()):
            year, term = parse_sid(sid)
            card = SemesterCard(self.plan, sid,
                                result["plan"].get(sid, []),
                                result["semester_credits"].get(sid, 0),
                                sv.max_semester_credits(year),
                                result["tentative_courses"])
            card.grid(row=0, column=col, sticky="nsew", padx=4, pady=4 )
            
    def selection_text(self):
        opts = self.options
        return f"{opts.major_box.get()} {opts.track_box.get()} Math: {opts.mtrack_box.get()}"