import random
import tkinter as tk

# --- Window & Palette ---
WIDTH, HEIGHT = 1280, 720
FPS = 60

BG_SKY = "#182234"
SOIL_BROWN = "#5c422e"
ROAD_GREY = "#444850"
FOOTPATH_GREY = "#878a91"
CONCRETE_GREY = "#6e737a"
MANHOLE_DARK = "#202630"
WATER_BLUE = "#3091eb"
WATER_DEEP = "#195faf"
DEBRIS_ORANGE = "#e6872d"
DEBRIS_GREEN = "#5faf4b"
BASKET_GREEN = "#37b973"
COMB_YELLOW = "#f5c837"
PANEL_BLUE = "#2d5fb4"
BOX_GREEN = "#2d8c55"
WHITE = "#f2f5fa"
MUTED = "#aab4c3"
ALERT_RED = "#eb4b4b"
WARN_AMBER = "#f5af32"
OK_GREEN = "#46d27d"
BAR_BG = "#101724"
BTN_IDLE = "#233046"
BTN_HOVER = "#314361"
BTN_ACTIVE = "#1f7a4c"
BTN_ALERT = "#8f2d2d"
BTN_WARN = "#9c6214"


class Debris:
    def __init__(self, x, y, kind="plastic"):
        self.x = x
        self.y = y
        self.kind = kind
        self.w = random.randint(12, 18)
        self.h = random.randint(6, 9)
        self.caught_on_screen = False
        self.in_basket = False


class SmartDrainSimulation:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Self-Cleaning Drain — Presentation Simulation")
        self.root.resizable(False, False)

        # Top presentation control bar with buttons
        self.control_bar = tk.Frame(root, bg=BAR_BG, padx=12, pady=8)
        self.control_bar.pack(side=tk.TOP, fill=tk.X)

        self.canvas_h = HEIGHT - 54
        self.canvas = tk.Canvas(
            root, width=WIDTH, height=self.canvas_h, bg=BG_SKY, highlightthickness=0
        )
        self.canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Geometry constants
        self.road_y = 265
        self.manhole_x = 640
        self.manhole_w = 210
        self.manhole_top = 280
        self.manhole_bot = 605

        self.reset_state()
        self.create_buttons()
        self.bind_keys()
        self.loop()

    def make_button(self, text, command):
        btn = tk.Button(
            self.control_bar,
            text=text,
            command=command,
            bg=BTN_IDLE,
            fg=WHITE,
            activebackground=BTN_HOVER,
            activeforeground=WHITE,
            relief=tk.FLAT,
            bd=0,
            padx=11,
            pady=6,
            font=("Arial", 10, "bold"),
            cursor="hand2",
        )
        btn.pack(side=tk.LEFT, padx=4)
        return btn

    def create_buttons(self):
        self.btn_old = self.make_button("1. Old Drain (T2-10)", lambda: self.set_mode(False))
        self.btn_smart = self.make_button("2. Smart Upgrade", lambda: self.set_mode(True))
        self.btn_rain = self.make_button("R. Rain & Debris", self.toggle_rain)
        self.btn_tide = self.make_button("T. High Tide / Full Pipe", self.toggle_tide)
        self.btn_forecast = self.make_button("F. Heavy Rain Forecast", self.trigger_forecast)
        self.btn_maint = self.make_button("M. Winch Maintenance", self.trigger_maintenance)

        self.btn_reset = tk.Button(
            self.control_bar,
            text="Space. Reset",
            command=self.reset_state,
            bg="#394354",
            fg=WHITE,
            activebackground="#4c5970",
            activeforeground=WHITE,
            relief=tk.FLAT,
            bd=0,
            padx=11,
            pady=6,
            font=("Arial", 10, "bold"),
            cursor="hand2",
        )
        self.btn_reset.pack(side=tk.RIGHT, padx=4)

    def is_basket_full(self):
        return self.basket_fill >= 0.999

    def sync_button_styles(self):
        self.btn_old.config(bg=BTN_ACTIVE if not self.smart_mode else BTN_IDLE)
        self.btn_smart.config(bg=BTN_ACTIVE if self.smart_mode else BTN_IDLE)
        self.btn_rain.config(bg=BTN_ACTIVE if self.raining else BTN_IDLE)
        self.btn_tide.config(bg=BTN_ALERT if self.main_pipe_full else BTN_IDLE)
        self.btn_forecast.config(bg="#8a6219" if self.forecast_heavy_rain else BTN_IDLE)

        maint_active = self.state in ("LIFTING", "EMPTYING", "LOWERING")
        if maint_active:
            self.btn_maint.config(bg=BTN_ACTIVE, text="M. Winch Maintenance (Running)")
        elif self.is_basket_full() and self.smart_mode:
            self.btn_maint.config(bg=BTN_WARN, text="M. Winch Maintenance (! FULL !)")
        else:
            self.btn_maint.config(bg=BTN_IDLE, text="M. Winch Maintenance")

    def bind_keys(self):
        self.root.bind("1", lambda e: self.set_mode(False))
        self.root.bind("2", lambda e: self.set_mode(True))
        self.root.bind("<r>", lambda e: self.toggle_rain())
        self.root.bind("<R>", lambda e: self.toggle_rain())
        self.root.bind("<t>", lambda e: self.toggle_tide())
        self.root.bind("<T>", lambda e: self.toggle_tide())
        self.root.bind("<f>", lambda e: self.trigger_forecast())
        self.root.bind("<F>", lambda e: self.trigger_forecast())
        self.root.bind("<m>", lambda e: self.trigger_maintenance())
        self.root.bind("<M>", lambda e: self.trigger_maintenance())
        self.root.bind("<space>", lambda e: self.reset_state())

    def set_mode(self, is_smart):
        self.smart_mode = is_smart
        self.sync_button_styles()

    def toggle_rain(self):
        self.raining = not self.raining
        self.sync_button_styles()

    def toggle_tide(self):
        self.main_pipe_full = not self.main_pipe_full
        self.sync_button_styles()

    def reset_state(self):
        self.smart_mode = True
        self.raining = True
        self.main_pipe_full = False
        self.forecast_heavy_rain = False

        # Hydraulic & sensor metrics (0.0 to 1.0)
        self.gutter_water = 0.15
        self.flow_rate = 0.85
        self.screen_blockage = 0.0
        self.basket_fill = 0.45
        self.main_pipe_level = 0.20

        # Actuator & maintenance states
        self.state = "MONITORING"
        self.comb_progress = 0.0
        self.comb_dir = 1
        self.basket_lift = 0.0
        self.maintenance_timer = 0.0
        self.blink_phase = 0.0
        self.alert_msg = "System nominal"
        self.alert_color = OK_GREEN

        self.debris_list = []
        self.rain_drops = [
            [random.randint(0, WIDTH), random.randint(0, self.road_y), random.uniform(7, 12)]
            for _ in range(110)
        ]
        self.spawn_timer = 0.0
        if hasattr(self, "btn_old"):
            self.sync_button_styles()

    def trigger_forecast(self):
        self.forecast_heavy_rain = True
        if self.smart_mode and not self.main_pipe_full and self.state in ("MONITORING", "BASKET_FULL"):
            self.state = "FORECAST_SWEEP"
            self.comb_dir = 1
            self.alert_msg = "Weather Forecast: Heavy rain ahead -> Pre-storm sweep"
            self.alert_color = WARN_AMBER
        self.sync_button_styles()

    def trigger_maintenance(self):
        if not self.smart_mode:
            self.alert_msg = "Old drain: Lift heavy concrete cover manually"
            self.alert_color = WARN_AMBER
            return
        if self.state in ("MONITORING", "BASKET_FULL"):
            self.state = "LIFTING"
            self.alert_msg = "Hatch unlocked + button pressed -> Winch lifting basket"
            self.alert_color = OK_GREEN
        self.sync_button_styles()

    def update(self, dt):
        self.blink_phase += dt * 6.0

        for drop in self.rain_drops:
            if self.raining:
                drop[0] -= drop[2] * 0.25
                drop[1] += drop[2]
                if drop[1] > self.road_y or drop[0] < 0:
                    drop[0] = random.randint(80, WIDTH)
                    drop[1] = random.randint(-40, 0)

        if self.raining:
            self.spawn_timer += dt
            if self.spawn_timer >= 0.45:
                self.spawn_timer = 0.0
                kind = random.choice(["plastic", "leaf"])
                self.debris_list.append(Debris(random.randint(140, 460), self.road_y - 8, kind))

        target_main = 0.92 if self.main_pipe_full else (0.42 if self.raining else 0.18)
        self.main_pipe_level += (target_main - self.main_pipe_level) * min(1.0, dt * 1.8)

        on_screen = [d for d in self.debris_list if d.caught_on_screen and not d.in_basket]
        self.screen_blockage = min(1.0, len(on_screen) / 12.0)

        if not self.smart_mode:
            fixed_grate_blocked = self.screen_blockage > 0.35 or self.main_pipe_full
            if fixed_grate_blocked and self.raining:
                self.flow_rate = max(0.05, self.flow_rate - dt * 0.4)
                self.gutter_water = min(1.0, self.gutter_water + dt * 0.22)
                self.state = "FLOODING (UNDETECTED)"
                self.alert_msg = "Old drain blocked/full -> Street flooding, no sensors!"
                self.alert_color = ALERT_RED
            else:
                target_flow = 0.85 if self.raining else 0.25
                self.flow_rate += (target_flow - self.flow_rate) * min(1.0, dt * 2.0)
                target_gutter = 0.35 if self.raining else 0.10
                self.gutter_water += (target_gutter - self.gutter_water) * min(1.0, dt * 2.0)
                self.state = "PASSIVE FLOW"
                self.alert_msg = "Standard T2-10 drain (no telemetry or auto-cleaning)"
                self.alert_color = MUTED
        else:
            if self.is_basket_full() and self.state not in ("LIFTING", "EMPTYING", "LOWERING"):
                self.state = "BASKET_FULL"
                self.alert_msg = "ALERT: BASKET FULL (100%) -> Dispatch crew & press Winch Maintenance!"
                self.alert_color = WARN_AMBER

            if self.state == "BASKET_FULL":
                self.alert_msg = "ALERT: BASKET FULL (100%) -> Dispatch crew & press Winch Maintenance!"
                self.alert_color = WARN_AMBER

            elif self.state == "MONITORING":
                if self.screen_blockage > 0.35 and self.gutter_water > 0.38:
                    if self.main_pipe_full:
                        self.state = "NO_SWEEP_ALERT"
                        self.alert_msg = "Main pipe FULL -> No sweep (save power), alert city!"
                        self.alert_color = ALERT_RED
                    else:
                        self.state = "SWEEPING"
                        self.comb_dir = 1
                        self.alert_msg = "Blockage detected (gutter up, flow down) -> Sweeping!"
                        self.alert_color = WARN_AMBER
                elif self.main_pipe_full:
                    self.alert_msg = "Main pipe full / high tide -> Alerting city flood centre"
                    self.alert_color = ALERT_RED
                else:
                    self.alert_msg = "Monitoring sensors (gutter, flow, main pipe) — Clear"
                    self.alert_color = OK_GREEN

            elif self.state == "NO_SWEEP_ALERT":
                if not self.main_pipe_full:
                    self.state = "SWEEPING"
                    self.comb_dir = 1

            elif self.state in ("SWEEPING", "FORECAST_SWEEP"):
                if self.main_pipe_full and self.state == "SWEEPING":
                    self.state = "NO_SWEEP_ALERT"
                    self.alert_msg = "Main pipe FULL -> Pausing sweep & alerting city"
                    self.alert_color = ALERT_RED
                else:
                    self.comb_progress += self.comb_dir * dt * 0.95
                    for d in on_screen:
                        if self.comb_dir == 1:
                            d.x += 130 * dt
                            d.y += 56 * dt
                            if d.x >= self.manhole_x + self.manhole_w - 55:
                                d.caught_on_screen = False
                                d.in_basket = True
                                self.basket_fill = min(1.0, self.basket_fill + 0.12)
                                if self.is_basket_full():
                                    self.state = "BASKET_FULL"
                                    self.forecast_heavy_rain = False
                                    break

                    if self.state != "BASKET_FULL":
                        if self.comb_progress >= 1.0:
                            self.comb_progress = 1.0
                            self.comb_dir = -1
                        elif self.comb_progress <= 0.0:
                            self.comb_progress = 0.0
                            self.comb_dir = 1
                            if len(on_screen) == 0:
                                self.forecast_heavy_rain = False
                                self.state = "MONITORING"

            elif self.state == "LIFTING":
                self.basket_lift = min(1.0, self.basket_lift + dt * 0.45)
                if self.basket_lift >= 1.0:
                    self.state = "EMPTYING"
                    self.maintenance_timer = 1.6
                    self.alert_msg = "Basket at footpath -> Worker emptying rubbish bag"
                    self.alert_color = OK_GREEN

            elif self.state == "EMPTYING":
                self.maintenance_timer -= dt
                self.basket_fill = max(0.0, self.basket_fill - dt * 0.65)
                if self.maintenance_timer <= 0:
                    self.debris_list = [d for d in self.debris_list if not d.in_basket]
                    self.state = "LOWERING"
                    self.alert_msg = "Basket emptied -> Lowering back onto rails"
                    self.alert_color = OK_GREEN

            elif self.state == "LOWERING":
                self.basket_lift = max(0.0, self.basket_lift - dt * 0.45)
                if self.basket_lift <= 0.0:
                    self.basket_lift = 0.0
                    self.state = "MONITORING"
                    self.alert_msg = "Maintenance complete -> Hatch locked, monitoring"
                    self.alert_color = OK_GREEN

            effective_drain = 0.0 if self.main_pipe_full else (1.0 - self.screen_blockage * 0.75)
            target_flow = (0.85 if self.raining else 0.25) * effective_drain
            self.flow_rate += (target_flow - self.flow_rate) * min(1.0, dt * 2.5)

            inflow = 0.24 if self.raining else -0.18
            outflow = 0.28 * effective_drain
            self.gutter_water = max(0.08, min(1.0, self.gutter_water + (inflow - outflow) * dt))

        inlet_x = self.manhole_x - 35
        for d in self.debris_list:
            if d.in_basket:
                basket_y = self.manhole_bot - 95 - self.basket_lift * 225
                d.x = self.manhole_x + self.manhole_w - 42 + random.randint(-8, 8)
                d.y = basket_y + 20
            elif not d.caught_on_screen:
                speed = 85 * max(0.15, self.flow_rate)
                d.x += speed * dt
                if d.x >= inlet_x:
                    if self.smart_mode:
                        d.caught_on_screen = True
                        d.x = self.manhole_x + 25
                        d.y = self.manhole_top + 60
                    else:
                        d.x = inlet_x - 6
                        d.y = self.road_y - 6 - self.gutter_water * 25
                        d.caught_on_screen = True

        self.sync_button_styles()

    def draw(self):
        c = self.canvas
        c.delete("all")

        # Soil, road, footpath
        c.create_rectangle(0, self.road_y, WIDTH, self.canvas_h, fill=SOIL_BROWN, outline="")
        c.create_rectangle(0, self.road_y - 12, self.manhole_x + 15, self.road_y + 4, fill=ROAD_GREY, outline="")
        c.create_rectangle(
            self.manhole_x + 15, self.road_y - 24, WIDTH, self.road_y + 4, fill=FOOTPATH_GREY, outline=""
        )

        # Gutter water pool
        water_h = int(self.gutter_water * 42)
        if water_h > 2:
            c.create_rectangle(
                120, self.road_y - 12 - water_h, self.manhole_x - 5, self.road_y - 12, fill=WATER_BLUE, outline=""
            )

        # Manhole chamber
        c.create_rectangle(
            self.manhole_x,
            self.manhole_top,
            self.manhole_x + self.manhole_w,
            self.manhole_bot,
            fill=MANHOLE_DARK,
            outline=CONCRETE_GREY,
            width=6,
        )

        # Main RC pipe
        pipe_y = self.manhole_bot - 42
        px1 = self.manhole_x + self.manhole_w - 6
        px2 = px1 + 260
        c.create_rectangle(px1, pipe_y - 22, px2, pipe_y + 22, fill=CONCRETE_GREY, outline="")
        c.create_rectangle(px1, pipe_y - 16, px2, pipe_y + 16, fill="#141920", outline="")
        pipe_fill_h = int(32 * self.main_pipe_level)
        if pipe_fill_h > 0:
            c.create_rectangle(
                px1,
                pipe_y + 16 - pipe_fill_h,
                px2,
                pipe_y + 16,
                fill=WATER_DEEP if self.main_pipe_full else WATER_BLUE,
                outline="",
            )

        # Water inside manhole
        manhole_water_h = int(max(12, self.flow_rate * 115 + self.main_pipe_level * 40))
        c.create_rectangle(
            self.manhole_x + 6,
            self.manhole_bot - 6 - manhole_water_h,
            self.manhole_x + self.manhole_w - 6,
            self.manhole_bot - 6,
            fill=WATER_BLUE,
            outline="",
        )

        s_x1, s_y1 = self.manhole_x + 16, self.manhole_top + 55
        s_x2, s_y2 = self.manhole_x + self.manhole_w - 58, self.manhole_top + 145

        if self.smart_mode:
            # Angled screen & sweeping comb
            c.create_line(s_x1, s_y1, s_x2, s_y2, fill=WHITE, width=4)
            cx = s_x1 + (s_x2 - s_x1) * self.comb_progress
            cy = s_y1 + (s_y2 - s_y1) * self.comb_progress
            c.create_line(cx, cy - 14, cx, cy + 12, fill=COMB_YELLOW, width=5)

            # Guide rail & lift-out basket
            rail_x = self.manhole_x + self.manhole_w - 28
            c.create_line(rail_x, self.road_y - 24, rail_x, self.manhole_bot - 15, fill=MUTED, width=3)

            basket_y = self.manhole_bot - 95 - self.basket_lift * 225
            basket_x = self.manhole_x + self.manhole_w - 58
            basket_outline = BASKET_GREEN
            if self.is_basket_full():
                basket_outline = WARN_AMBER if int(self.blink_phase) % 2 == 0 else ALERT_RED
                c.create_rectangle(
                    basket_x - 4,
                    basket_y - 4,
                    basket_x + 48,
                    basket_y + 56,
                    outline=basket_outline,
                    width=2,
                )
                c.create_text(
                    basket_x + 22,
                    basket_y - 14,
                    text="BASKET FULL!",
                    fill=WARN_AMBER,
                    font=("Arial", 9, "bold"),
                )

            c.create_rectangle(basket_x, basket_y, basket_x + 44, basket_y + 52, outline=basket_outline, width=3)
            fill_h = int(46 * self.basket_fill)
            if fill_h > 0:
                c.create_rectangle(
                    basket_x + 3,
                    basket_y + 49 - fill_h,
                    basket_x + 41,
                    basket_y + 49,
                    fill=DEBRIS_ORANGE,
                    outline="",
                )

            # Maintenance hatch
            hatch_open = self.state in ("LIFTING", "EMPTYING", "LOWERING")
            hatch_x = self.manhole_x + self.manhole_w - 55
            if hatch_open:
                c.create_line(hatch_x, self.road_y - 24, hatch_x - 26, self.road_y - 46, fill=WARN_AMBER, width=5)
            else:
                c.create_rectangle(
                    hatch_x, self.road_y - 28, hatch_x + 50, self.road_y - 22, fill=CONCRETE_GREY, outline=""
                )

            # Solar panel + controller box
            post_x = self.manhole_x + 280
            c.create_line(post_x, self.road_y - 24, post_x, 105, fill=MUTED, width=6)
            c.create_rectangle(post_x - 22, 175, post_x + 22, 230, fill=BOX_GREEN, outline="")
            c.create_line(post_x - 45, 103, post_x + 55, 77, fill=PANEL_BLUE, width=8)
            c.create_text(post_x + 5, 58, text="Solar + Controller", fill=WHITE, font=("Arial", 10))
        else:
            # Fixed debris grate & concrete cover
            grate_x = self.manhole_x - 10
            for i in range(6):
                c.create_line(
                    grate_x,
                    self.road_y - 22 + i * 8,
                    grate_x + 18,
                    self.road_y + 18 + i * 4,
                    fill=CONCRETE_GREY,
                    width=4,
                )
            c.create_rectangle(
                self.manhole_x - 5,
                self.road_y - 26,
                self.manhole_x + self.manhole_w + 5,
                self.road_y - 12,
                fill=CONCRETE_GREY,
                outline="",
            )

        # Debris
        for d in self.debris_list:
            color = DEBRIS_ORANGE if d.kind == "plastic" else DEBRIS_GREEN
            c.create_oval(d.x, d.y, d.x + d.w, d.y + d.h, fill=color, outline="")

        # Rain
        if self.raining:
            for drop in self.rain_drops:
                c.create_line(drop[0], drop[1], drop[0] - 2, drop[1] + 8, fill="#82afe1")

        # HUD Header
        c.create_rectangle(0, 0, WIDTH, 56, fill="#101724", outline="")
        mode_label = (
            "SMART UPGRADE KIT (MANHOLE + SENSORS + WINCH)"
            if self.smart_mode
            else "OLD DRAIN (THAI SHEET T2-10 FIXED GRATE)"
        )
        c.create_text(20, 28, anchor="w", text=mode_label, fill=WHITE, font=("Arial", 15, "bold"))

        # HUD Status Panel
        alert_box_outline = "#3c4b64"
        alert_box_fill = "#121a28"
        if self.state == "BASKET_FULL" and int(self.blink_phase) % 2 == 0:
            alert_box_outline = WARN_AMBER
            alert_box_fill = "#2a2010"

        c.create_rectangle(20, 68, 525, 240, fill=alert_box_fill, outline=alert_box_outline, width=2)
        lines = [
            f"State: {self.state}",
            f"Gutter Level: {int(self.gutter_water * 100)}%   |   Flow Rate: {int(self.flow_rate * 100)}%",
            f"Screen Debris: {int(self.screen_blockage * 100)}%   |   Basket Fill: {int(self.basket_fill * 100)}%",
            f"Main Pipe Level: {int(self.main_pipe_level * 100)}% ({'FULL/HIGH TIDE' if self.main_pipe_full else 'NORMAL'})",
            f"Rain: {'ON' if self.raining else 'OFF'}   |   Forecast Alert: {'HEAVY RAIN' if self.forecast_heavy_rain else 'NONE'}",
        ]
        for idx, text in enumerate(lines):
            c.create_text(34, 86 + idx * 22, anchor="w", text=text, fill=WHITE, font=("Arial", 11))

        c.create_text(34, 212, anchor="w", text=self.alert_msg, fill=self.alert_color, font=("Arial", 10, "bold"))

    def loop(self):
        self.update(1.0 / FPS)
        self.draw()
        self.root.after(int(1000 / FPS), self.loop)


if __name__ == "__main__":
    root = tk.Tk()
    SmartDrainSimulation(root)
    root.mainloop()
