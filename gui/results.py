import customtkinter as ctk
from gui import service as sv

PILL_COLOURS = {
    "default": (("#E6EDF8", "#22355A"), ("#1F3A7A", "#DCE6F7")),
    "math": (("#FBF0D2", "#4A3A12"), ("#9A6B00", "#F2C14E"))
}

ALGO_NAMES = {"csp": "CSP", "greedy": "Greedy"}

ROW_COLOURS = {   # (background, text) as (light, dark) pairs
    "csp":    (("#E6EDF8", "#22355A"), ("#1F3A7A", "#DCE6F7")),
    "greedy": (("#E3EEFC", "#1E3B66"), ("#2F6FD6", "#8DB8F5")),
}

STATUS_TEXT = {
    "limit_reached": "Search limit reached, try different choices",
    "infeasible": "No valid plan for these choices",
    "partial": "Partial plan"
}

def parse_sid(sid):
    s = sid.index("S")
    return int(sid[1:s]), int(sid[s + 1:])

class SemesterCard(ctk.CTkFrame):
    def __init__(self, master, sid, courses, credits, max_credits, tentative=()):
        super().__init__(master, corner_radius=10, border_width=1, border_color=("#DDE3EE", "#2A3B5C"))
        
        year, term = parse_sid(sid)
        small = ctk.CTkFont(size=11)
        
        #Headings
        ctk.CTkLabel(self, text=f"Year {year}", font=ctk.CTkFont(size=14, weight="bold"),
                     height=20).pack(anchor="w", padx=12, pady=(12,0))
        ctk.CTkLabel(self, text=f"Summer" if term == 3 else f"Semester {term}", font=small, text_color="gray50",
                     height=16).pack(anchor="w", padx=12, pady=(0,8))

        #Bototm
        ctk.CTkLabel(self, text=f"{credits} / {max_credits} cr", font=small, text_color="gray50",
                     height=16).pack(side="bottom")
        self.bar = ctk.CTkProgressBar(self, height=6)
        self.bar.set(min(credits / max_credits, 1))
        self.bar.pack(side="bottom", fill="x", padx=12, pady=(12,4))
        
        self.course_labels = []
        
        for code in courses:
            bg,fg = PILL_COLOURS["math" if code.startswith("MATH") else "default"]
            pill = ctk.CTkFrame(self, fg_color=bg, corner_radius=6)
            pill.pack(fill="x", padx=8, pady=2)
            
            text = f"{code}" #{sv.course_title(code)}
            
            if code in tentative:
                text+= " *"
            label = ctk.CTkLabel(pill, text=text, text_color=fg, height=24, font=ctk.CTkFont(size=12, weight="bold"))
            label.pack(side="left", padx=8)
            ctk.CTkLabel(pill, text=f"{sv.course_credits(code)} cr", text_color=fg, font=small, height=24).pack(side="right", padx=8)
            self.course_labels.append(label)
            
        if not courses:
            ctk.CTkLabel(self, text="No courses", text_color="#7F7F7F").pack(anchor="w", padx=12)
               
def semester_label(sid):
    year = int(sid[1:sid.index("S")])
    term = int(sid[sid.index("S") + 1:])
    return f"Year {year} Summer" if term == 3 else f"Year {year} Semester {term}"

def result_message(result):
    if result["complete"]:
        if result.get("tentative_courses"):
            return "All requirements met (some times TBC)"
        return "All requirements met"
    status = result["status"]
    if result.get("full_search_status") == "limit_reached":
        status = "limit_reached"
    text = STATUS_TEXT.get(status, status)
    return f"{text} {result['credit_shortfall']} credits short"

class ResultsPanel(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        ctk.CTkLabel(self, text="Results", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=16, pady=(14, 0))
        self.subtitle = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=11), text_color="gray50")
        self.subtitle.pack(anchor="w", padx=16)
        self.rows = ctk.CTkFrame(self, fg_color="transparent")
        self.rows.pack(fill="x", padx=12, pady=(6, 14))
        self.clear()

    def clear(self, message="Run a planner to see results"):
        for w in self.rows.winfo_children():
            w.destroy()
        self.subtitle.configure(text="")
        ctk.CTkLabel(self.rows, text=message, text_color="gray50").pack(anchor="w", padx=4)
    
    def show(self, runs, subtitle):
        for w in self.rows.winfo_children():
            w.destroy()
        self.subtitle.configure(text=subtitle)

        for algo, result in runs:
            bg, fg = ROW_COLOURS.get(algo, PILL_COLOURS["default"])
            row = ctk.CTkFrame(self.rows, fg_color=bg, corner_radius=6)
            row.pack(fill="x", pady=3)
            row.grid_columnconfigure(3, weight=1)       # pushes the message to the right

            n_courses = sum(len(c) for c in (result.get("plan") or {}).values())
            cells = [
                ALGO_NAMES.get(algo, algo),
                f"{n_courses} courses scheduled",
                f"{result['execution_time']:.2f} s execution time", result_message(result)
            ]
            for col, text in enumerate(cells):
                font = ctk.CTkFont(size=13, weight="bold") if col == 0 else ctk.CTkFont(size=12)
                ctk.CTkLabel(row, text=text, text_color=fg, font=font).grid(
                    row=0, column=col, sticky="e" if col == 3 else "w", padx=12, pady=8)