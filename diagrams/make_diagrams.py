#!/usr/bin/env python3
"""Rebuild the eight textbook circuit diagrams for muse-review.

The PNGs are drawn from the wiring transcription in ../交接-GPT重做电路图.md
and checked against the eight corresponding photographs in ../photos/.  The
script needs Python 3, Pillow, and the Noto Sans CJK fonts at FONT_PATH and
FONT_BOLD_PATH. It writes the same PNGs to diagrams/ and apk/assets/diagrams/
so the lecture pages and APK stay in sync.
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "diagrams"
APK_OUT = ROOT / "apk" / "assets" / "diagrams"
FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_BOLD_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

BLACK = (18, 22, 28)
GRAY = (90, 98, 108)
LIGHT = (224, 229, 235)
WHITE = (255, 255, 255)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD_PATH if bold else FONT_PATH, size=size)


class Page:
    def __init__(self, title: str, subtitle: str = "", width: int = 3000, height: int = 1800):
        self.im = Image.new("RGB", (width, height), WHITE)
        self.d = ImageDraw.Draw(self.im)
        self.w, self.h = width, height
        self.d.text((90, 42), title, font=font(44, True), fill=BLACK)
        if subtitle:
            self.d.text((92, 99), subtitle, font=font(23), fill=GRAY)
        self.d.line((90, 155, width - 90, 155), fill=BLACK, width=3)

    def txt(self, x: int, y: int, s: str, size: int = 22, bold: bool = False,
            fill=BLACK, anchor: str = "la"):
        self.d.text((x, y), s, font=font(size, bold), fill=fill, anchor=anchor)

    def line(self, pts, width: int = 4, fill=BLACK):
        self.d.line(pts, fill=fill, width=width, joint="curve")

    def dot(self, x: int, y: int, r: int = 7):
        self.d.ellipse((x-r, y-r, x+r, y+r), fill=BLACK)

    def ground(self, x: int, y: int, label: str = "GND"):
        self.line([(x, y), (x, y + 18)])
        self.line([(x-28, y+18), (x+28, y+18)], 4)
        self.line([(x-19, y+28), (x+19, y+28)], 4)
        self.line([(x-9, y+38), (x+9, y+38)], 4)
        if label:
            self.txt(x, y+44, label, 17, fill=GRAY, anchor="ma")

    def vcc(self, x: int, y: int, label: str = "+5V"):
        self.line([(x, y), (x, y-42)])
        self.d.polygon([(x, y-66), (x-18, y-42), (x+18, y-42)], outline=BLACK, fill=WHITE)
        self.txt(x+28, y-62, label, 22, bold=True, anchor="lm")

    def resistor_h(self, x0: int, x1: int, y: int, label: str = "", value: str = "", body: int = 90):
        mid = (x0+x1)//2
        half = body//2
        self.line([(x0, y), (mid-half, y)])
        self.d.rectangle((mid-half, y-16, mid+half, y+16), outline=BLACK, width=4, fill=WHITE)
        self.line([(mid+half, y), (x1, y)])
        if label or value:
            self.txt(mid, y-42, " ".join(x for x in (label, value) if x), 18, anchor="ma")
        return (x0, y), (x1, y)

    def resistor_v(self, x: int, y0: int, y1: int, label: str = "", value: str = "", body: int = 76):
        mid = (y0+y1)//2
        half = body//2
        self.line([(x, y0), (x, mid-half)])
        self.d.rectangle((x-16, mid-half, x+16, mid+half), outline=BLACK, width=4, fill=WHITE)
        self.line([(x, mid+half), (x, y1)])
        if label or value:
            self.txt(x+25, mid, " ".join(z for z in (label, value) if z), 17, anchor="lm")
        return (x, y0), (x, y1)

    def cap_h(self, x0: int, x1: int, y: int, label: str = "", value: str = "", polarized=False):
        mid = (x0+x1)//2
        self.line([(x0, y), (mid-8, y)])
        self.line([(mid-8, y-25), (mid-8, y+25)], 4)
        self.line([(mid+8, y-25), (mid+8, y+25)], 4)
        self.line([(mid+8, y), (x1, y)])
        if polarized:
            self.txt(mid-25, y-34, "+", 22, True, anchor="mm")
        if label or value:
            self.txt(mid, y+32, " ".join(z for z in (label, value) if z), 17, anchor="ma")
        return (x0, y), (x1, y)

    def cap_v(self, x: int, y0: int, y1: int, label: str = "", value: str = "", polarized=False):
        mid = (y0+y1)//2
        self.line([(x, y0), (x, mid-8)])
        self.line([(x-25, mid-8), (x+25, mid-8)], 4)
        self.line([(x-25, mid+8), (x+25, mid+8)], 4)
        self.line([(x, mid+8), (x, y1)])
        if polarized:
            self.txt(x+37, mid-18, "+", 22, True, anchor="lm")
        if label or value:
            self.txt(x+34, mid+5, " ".join(z for z in (label, value) if z), 17, anchor="lm")
        return (x, y0), (x, y1)

    def crystal_v(self, x: int, y0: int, y1: int, label: str):
        mid = (y0+y1)//2
        self.line([(x, y0), (x, mid-20)])
        self.line([(x-24, mid-14), (x+24, mid-14)], 4)
        self.line([(x-24, mid+14), (x+24, mid+14)], 4)
        self.line([(x, mid+20), (x, y1)])
        self.txt(x+36, mid, label, 18, anchor="lm")

    def button_h(self, x0: int, x1: int, y: int, label: str = "", open_button=True):
        mid = (x0+x1)//2
        gap = 22
        self.line([(x0, y), (mid-gap, y)])
        self.line([(mid+gap, y), (x1, y)])
        self.d.ellipse((mid-gap-5, y-5, mid-gap+5, y+5), fill=BLACK)
        self.d.ellipse((mid+gap-5, y-5, mid+gap+5, y+5), fill=BLACK)
        if open_button:
            self.line([(mid-gap, y-2), (mid+gap-4, y-26)], 4)
        else:
            self.line([(mid-gap, y), (mid+gap, y)])
        self.line([(mid-18, y-34), (mid+18, y-34)], 3)
        if label:
            self.txt(mid, y-66, label, 18, anchor="ma")
        return (x0, y), (x1, y)

    def led_h(self, x0: int, x1: int, y: int, label: str = ""):
        mid = (x0+x1)//2
        self.line([(x0, y), (mid-32, y)])
        # Standard diode wedge and cathode bar, anode at left.
        self.d.polygon([(mid-28, y-25), (mid-28, y+25), (mid+8, y)], fill=WHITE, outline=BLACK)
        self.line([(mid+13, y-29), (mid+13, y+29)], 5)
        self.line([(mid+18, y), (x1, y)])
        # Two emitted-light arrows.
        self.line([(mid-6, y-23), (mid+8, y-43)], 3)
        self.line([(mid+3, y-23), (mid+17, y-43)], 3)
        self.d.polygon([(mid+8, y-43), (mid+1, y-39), (mid+8, y-34)], fill=BLACK)
        self.d.polygon([(mid+17, y-43), (mid+10, y-39), (mid+17, y-34)], fill=BLACK)
        if label:
            self.txt(mid, y-34, label, 15, anchor="ma")
        return (x0, y), (x1, y)

    def net_label(self, x: int, y: int, label: str, direction: str = "right"):
        # Open net labels make long pin-to-pin connections unambiguous without
        # routing a bundle of crossing wires across a page.
        if direction == "right":
            self.line([(x, y), (x+34, y)])
            self.d.polygon([(x+34, y), (x+48, y-10), (x+48, y+10)], outline=BLACK, fill=WHITE)
            self.txt(x+56, y, label, 18, bold=True, anchor="lm")
        else:
            self.line([(x-34, y), (x, y)])
            self.d.polygon([(x-34, y), (x-48, y-10), (x-48, y+10)], outline=BLACK, fill=WHITE)
            self.txt(x-56, y, label, 18, bold=True, anchor="rm")

    def notes(self, lines, y=None):
        y = y if y is not None else self.h - 210
        self.d.line((90, y-20, self.w-90, y-20), fill=LIGHT, width=2)
        self.txt(95, y-8, "核对注记", 20, True, fill=GRAY)
        yy = y+24
        for line in lines:
            self.txt(98, yy, "• " + line, 19, fill=BLACK)
            yy += 31

    def save(self, filename: str):
        OUT.mkdir(parents=True, exist_ok=True)
        APK_OUT.mkdir(parents=True, exist_ok=True)
        p = OUT / filename
        self.im.save(p, format="PNG", optimize=True)
        self.im.save(APK_OUT / filename, format="PNG", optimize=True)


MCU_PIN_NAMES = {
    1:"P1.0", 2:"P1.1", 3:"P1.2", 4:"P1.3", 5:"P1.4", 6:"P1.5", 7:"P1.6", 8:"P1.7",
    9:"RST", 10:"P3.0/RXD", 11:"P3.1/TXD", 12:"P3.2/INT0", 13:"P3.3/INT1",
    14:"P3.4/T0", 15:"P3.5/T1", 16:"P3.6/WR", 17:"P3.7/RD", 18:"XTAL2", 19:"XTAL1", 20:"GND",
    21:"P2.0/A8", 22:"P2.1/A9", 23:"P2.2/A10", 24:"P2.3/A11", 25:"P2.4/A12", 26:"P2.5/A13",
    27:"P2.6/A14", 28:"P2.7/A15", 29:"PSEN", 30:"ALE", 31:"EA", 32:"P0.7/AD7", 33:"P0.6/AD6",
    34:"P0.5/AD5", 35:"P0.4/AD4", 36:"P0.3/AD3", 37:"P0.2/AD2", 38:"P0.1/AD1", 39:"P0.0/AD0", 40:"VCC",
}


def draw_mcu40(p: Page, x: int, y: int, name: str, step: int = 43, w: int = 450):
    pad = 68
    h = pad + 20*step
    p.d.rectangle((x, y, x+w, y+h), outline=BLACK, width=4, fill=WHITE)
    p.txt(x+w//2, y+27, name, 23, True, anchor="mm")
    pins = {}
    for i in range(20):
        yy = y+pad+i*step
        n = i+1
        p.line([(x, yy), (x-52, yy)], 3)
        p.txt(x+12, yy, MCU_PIN_NAMES[n], 17, anchor="lm")
        p.txt(x-61, yy, str(n), 16, anchor="rm", fill=GRAY)
        pins[n] = (x-52, yy)
    for i in range(20):
        yy = y+pad+i*step
        n = 40-i
        p.line([(x+w, yy), (x+w+52, yy)], 3)
        p.txt(x+w-12, yy, MCU_PIN_NAMES[n], 17, anchor="rm")
        p.txt(x+w+61, yy, str(n), 16, anchor="lm", fill=GRAY)
        pins[n] = (x+w+52, yy)
    return pins


def supply_mcu_pin(p: Page, pins, n: int, label: str = "+5V"):
    x, y = pins[n]
    p.line([(x, y), (x+100, y)])
    p.vcc(x+100, y, label)


def make_min_system():
    p = Page("图 2-19　AT89S52 单片机最小应用系统", "教材原图保留其简化芯片画法；引脚号仅补注实际编号。", 2800, 1650)
    x, y, w, h = 1360, 290, 460, 990
    p.d.rectangle((x, y, x+w, y+h), outline=BLACK, width=5, fill=WHITE)
    p.txt(x+w/2, y+70, "AT89S52", 38, True, anchor="mm")
    ports = [("P0", 500), ("P1", 680), ("P2", 860), ("P3", 1040)]
    for lab, yy in ports:
        p.line([(x+w, yy), (x+w+150, yy)], 4)
        p.line([(x+w+150, yy), (x+w+190, yy-20)], 3)
        p.line([(x+w+150, yy), (x+w+190, yy+20)], 3)
        p.line([(x+w+190, yy-20), (x+w+240, yy-20)], 3)
        p.line([(x+w+190, yy+20), (x+w+240, yy+20)], 3)
        p.txt(x+w+255, yy, f"{lab}  ×8 双向口", 24, anchor="lm")
    p.txt(x+20, 520, "XTAL1", 26, True)
    p.txt(x+20, 650, "XTAL2", 26, True)
    p.txt(x+20, 830, "RST", 26, True)
    p.txt(x+20, 1120, "EA", 26, True)
    p.txt(x-40, 495, "19", 19, fill=GRAY, anchor="rm")
    p.txt(x-40, 645, "18", 19, fill=GRAY, anchor="rm")
    # Crystal and two grounded load capacitors.
    p.line([(x, 520), (1120, 520)])
    p.line([(x, 650), (1120, 650)])
    p.crystal_v(1120, 520, 650, "11.0592 MHz")
    p.line([(1120, 520), (960, 520)])
    p.cap_v(960, 520, 590, "C1", "30 pF")
    p.ground(960, 590)
    p.line([(1120, 650), (870, 650)])
    p.cap_v(870, 650, 720, "C2", "30 pF")
    p.ground(870, 720)
    # Reset node: CR to +5 V, SR + RS to +5 V, RK to ground.
    ry = 865
    p.line([(x, ry), (1050, ry)])
    p.dot(1050, ry)
    p.line([(1050, ry), (1050, 785)])
    p.cap_v(1050, 785, 865, "CR", "值未标", polarized=True)
    p.vcc(1050, 785, "+5V")
    p.resistor_v(1050, ry, 1000, "RK", "值未标")
    p.ground(1050, 1000)
    p.line([(1050, ry), (870, ry)])
    p.button_h(660, 810, 930, "SR")
    p.vcc(660, 930, "+5V")
    p.resistor_h(810, 1045, 930, "RS", "值未标")
    p.line([(1045, 930), (1045, ry), (1050, ry)])
    # EA is tied high; the original does not draw power and ground pins.
    ea_y = 1120
    p.line([(x, ea_y), (1120, ea_y)])
    p.vcc(1120, ea_y, "+5V")
    p.notes([
        "RST、EA 脚号原图未标；实际分别为 9 脚、31 脚。CR、RS、RK 阻值/容量未标，未补数值。",
        "原图未画 VCC(40)、GND(20)、ALE(30)、PSEN(29)；本图不补画这些连接。",
    ], y=1380)
    p.save("fig2-19-min-system.png")


def draw_led_bank(p: Page, pins, chip_x: int, values: str, diode_to_mcu: bool,
                  first: int, lead_x: int = 250, label_prefix: str = "LED", y_offset: int = 0,
                  label_note: str = "", label_overrides=None,
                  solid_led: bool = False, label_near_led: bool = False):
    # P1.0 ... P1.7 in the drawing are pins 1 ... 8.
    for i in range(8):
        y = pins[i+1][1]
        led_label = label_overrides.get(i, f"{label_prefix}{i}") if label_overrides else f"{label_prefix}{i}"
        x0 = lead_x
        p.vcc(x0, y, "+5V") if i == 0 else None
        if i == 0:
            p.line([(x0, y-42), (x0, pins[1][1]-42)])
        if i:
            p.line([(x0, pins[1][1]-42), (x0, y)])
        p.dot(x0, y)
        if diode_to_mcu:
            if solid_led:
                cx = x0+112
                p.line([(x0, y), (cx-20, y)])
                p.d.ellipse((cx-20, y-20, cx+20, y+20), fill=BLACK, outline=BLACK)
                p.line([(cx+20, y), (x0+185, y)])
                p.resistor_h(x0+185, x0+485, y, body=84)
                p.txt(x0+335, y, f"R{first+i}", 14, anchor="mm")
            else:
                p.resistor_h(x0, x0+300, y, body=84)
                p.txt(x0+150, y, f"R{first+i}", 14, anchor="mm")
                p.led_h(x0+300, x0+485, y)
            outx = x0+485
        else:
            p.led_h(x0, x0+185, y)
            p.resistor_h(x0+185, x0+485, y, body=84)
            p.txt(x0+335, y, f"R{first+i}", 14, anchor="mm")
            outx = x0+485
        p.line([(outx, y), pins[i+1]])
        if label_near_led:
            p.txt(outx+95, y-17, led_label, 15, anchor="lm")
        else:
            p.txt(outx+95, y-17, led_label, 15, anchor="lm")
    if label_note:
        p.txt(lead_x, pins[1][1]-95, label_note, 20, True)


def make_water_led():
    p = Page("图 5-2　例 5-1：AT89C52 流水灯电路", "LED 阳极经 110 Ω 电阻接 VCC；P1 低电平点亮。", 3000, 1800)
    pins = draw_mcu40(p, 1900, 250, "U1　AT89C52", step=44, w=450)
    draw_led_bank(p, pins, 1900, "110 Ω", True, 1, lead_x=300, label_prefix="LED")
    # Label LEDs as LED0...LED7 and preserve the book's R1...R8 designators.
    # Reset and oscillator networks use separate named nets, as in textbook schematics.
    p.txt(300, 225, "R1–R8 = 110 Ω", 20, True)
    p.net_label(*pins[9], "RST", "left")
    # Crystal between XTAL1/XTAL2; each node has its own 30 pF capacitor to GND.
    a, b = pins[19], pins[18]
    p.net_label(*a, "XTAL1", "left")
    p.net_label(*b, "XTAL2", "left")
    ox, oy1, oy2 = 1000, 1190, 1290
    p.txt(720, 1114, "X1　晶振（频率原图未标）", 19, True)
    p.crystal_v(ox, oy1, oy2, "X1")
    p.line([(ox, oy1), (880, oy1)])
    p.line([(ox, oy2), (880, oy2)])
    p.cap_h(700, 880, oy1, "C1", "30 pF")
    p.ground(700, oy1)
    p.cap_h(700, 880, oy2, "C2", "30 pF")
    p.ground(700, oy2)
    p.net_label(ox, oy1, "XTAL1", "right")
    p.net_label(ox, oy2, "XTAL2", "right")
    # Reset network: C3 to VCC, R9 pull-down, and pushbutton/R10 branch.
    sx, sy = 1160, 925
    p.txt(720, 820, "RST 上电 / 手动复位", 20, True)
    p.line([(sx, sy), (1710, sy)])
    p.net_label(1710, sy, "RST", "right")
    p.cap_v(1250, 795, sy, "C3", "10 μF", polarized=True)
    p.vcc(1250, 795, "+5V")
    p.resistor_v(1510, sy, 1060, "R9", "10 kΩ")
    p.ground(1510, 1060)
    # Series button and R10 from VCC to RST, routed below the node.
    p.vcc(900, 1110, "+5V")
    p.button_h(900, 1120, 1110, "")
    p.resistor_h(1120, 1450, 1110, "R10", "1 kΩ")
    p.line([(1450, 1110), (1710, 1110), (1710, sy)])
    # EA tied to +5 V; ALE/PSEN remain open stubs as shown in the photograph.
    supply_mcu_pin(p, pins, 31, "+5V")
    p.txt(1650, 1320, "PSEN(29)、ALE(30)：未接", 18, fill=GRAY)
    p.notes([
        "按原图标注：U1 为 AT89C52，PSEN 旁误印 RSEN；该误印保留在注记中。",
        "C1=C2=30 pF；C3=10 μF；R9=10 kΩ；按键支路 R10=1 kΩ。EA(31) 接 VCC。",
        "按键原图未标位号；VCC(40)/GND(20) 原图未画连接，本图仅保留引脚桩。",
    ], y=1485)
    p.save("fig5-2-water-led.png")


def make_lcd1602():
    p = Page("图 5-19　例 5-9：AT89C52 与 LCD1602 接口", "按教材图 5-19 的 14 根可见接口线复现；LCD 背光脚未画。", 3200, 1850)
    pins = draw_mcu40(p, 350, 250, "U1　AT89C52", step=43, w=470)
    # LCD module body and explicit 1..14 connector pins; module pins ascend upward
    # so D0..D7 align with the P2 bus and keep every mapping legible.
    lx, ly, lw, lh = 2150, 280, 640, 1040
    p.d.rectangle((lx, ly, lx+lw, ly+lh), outline=BLACK, width=5, fill=WHITE)
    p.txt(lx+lw//2, ly+80, "LCD1602 / LM016L", 32, True, anchor="mm")
    p.txt(lx+lw//2, ly+125, "字符型液晶模块", 21, fill=GRAY, anchor="mm")
    names = {1:"VSS",2:"VDD",3:"VEE",4:"RS",5:"RW",6:"E",7:"D0",8:"D1",9:"D2",10:"D3",11:"D4",12:"D5",13:"D6",14:"D7"}
    # Pin 1 is low on the body; pin 14 is high, matching a vertical connector symbol.
    lcd_pins = {}
    spacing = 53
    base_y = ly+lh-90
    for n in range(1,15):
        yy = base_y-(n-1)*spacing
        p.line([(lx, yy), (lx-65, yy)], 3)
        p.txt(lx+18, yy, str(n), 17, fill=GRAY, anchor="lm")
        p.txt(lx+58, yy, f"{names[n]}", 20, anchor="lm")
        lcd_pins[n] = (lx-65, yy)
    # Power and contrast.
    p.ground(*lcd_pins[1])
    p.net_label(*lcd_pins[2], "+5V", "left")
    p.net_label(*lcd_pins[3], "VEE", "left")
    # Controller mapping by labelled nets, equivalent to the crossing-free bus labels used in schematics.
    map_specs = [(4,10,"RS / P3.0"),(5,11,"RW / P3.1"),(6,12,"E / P3.2")]
    for lcd_n, mcu_n, label in map_specs:
        p.net_label(*lcd_pins[lcd_n], label, "left")
        p.net_label(*pins[mcu_n], label, "left")
    for bit in range(8):
        lcd_n = 7+bit
        mcu_n = 21+bit
        net = f"D{bit} / P2.{bit}"
        p.net_label(*lcd_pins[lcd_n], net, "left")
        p.net_label(*pins[mcu_n], net, "right")
    # Potentiometer drawn as a three-terminal variable resistor.
    px, py = 1470, 430
    p.txt(px, py-80, "RV1　1 kΩ", 21, True, anchor="ma")
    p.line([(px-200, py), (px-70, py)])
    p.resistor_h(px-70, px+70, py, body=95)
    p.line([(px+70, py), (px+200, py)])
    p.vcc(px-200, py, "+5V")
    p.ground(px+200, py)
    p.net_label(px, py+68, "VEE", "right")
    p.d.polygon([(px-12, py+49),(px+12,py+49),(px,py+68)], fill=BLACK)
    supply_mcu_pin(p, pins, 31, "+5V")
    p.txt(115, 1325, "MCU 未接脚按原图保留短桩；EA(31) 接 +5V，ALE/PSEN（原图印 RSEN）未接。", 18, fill=GRAY)
    p.notes([
        "LCD pin 1 VSS→GND；2 VDD→+5V；3 VEE→RV1 滑动端；4/5/6 分别接 P3.0/P3.1/P3.2。",
        "LCD pin 7–14 D0–D7 分别接 P2.0–P2.7（MCU pin 21–28）；15/16 原图未画。",
        "正文提及 RP1/RP2，但图 5-19 未绘出，未添加。",
    ], y=1510)
    p.save("fig5-19-lcd1602.png")


def make_interrupt(two=False):
    num = "6-11" if two else "6-10"
    title = "图 6-11　例 6-4：两个外部中断控制 8 只 LED" if two else "图 6-10　例 6-3：单一外部中断控制 8 只 LED"
    sub = "LED 阳极接 VCC，阴极经 470 Ω 接 P1.0–P1.7；按键低电平触发。"
    p = Page(title, sub, 3000, 1800)
    mcu_name = "U1　AT89C52" if two else "U1　AT89C512（原图芯片标注）"
    pins = draw_mcu40(p, 1850, 250, mcu_name, step=44, w=450)
    draw_led_bank(p, pins, 1850, "470 Ω", False, 7, lead_x=300, label_prefix="D",
                  label_overrides={0:"D0 / LED-YELLOW"})
    p.txt(300, 205, "LED 阳极共接 VCC", 20, True)
    # Show untied crystal/reset stubs exactly as in the source; no oscillator/reset network.
    for n, lab in [(19,"XTAL1(19)"),(18,"XTAL2(18)"),(9,"RST(9)"),(29,"PSEN(29)"),(30,"ALE(30)")]:
        p.txt(pins[n][0]-8, pins[n][1]-27, "未接", 15, fill=GRAY, anchor="rm")
    supply_mcu_pin(p, pins, 31, "+5V")
    # External interrupt pull-up and switch branches.
    if two:
        keys = [(12,"K1","P3.2/INT0",850,900,1120,1400),
                (13,"K2","P3.3/INT1",1120,1350,1490,1670)]
        for pin, key, lab, yy, rx, nx, gx in keys:
            p.vcc(rx, yy, "+5V")
            p.resistor_v(rx, yy, yy+135)
            p.txt(rx-24, yy+67, "上拉值未标", 15, anchor="rm")
            p.line([(rx, yy+135), (nx, yy+135), (nx, yy+40)])
            # Route each switch node directly to its MCU pin on a separate track.
            p.line([(nx, yy+40), (nx, pins[pin][1]), pins[pin]], 3)
            p.button_h(nx, gx, yy+40, key)
            p.ground(gx, yy+40)
    else:
        pin = 12
        yy = 970
        rx, nx, gx = 900, 1120, 1430
        p.vcc(rx, yy-30, "+5V")
        p.resistor_v(rx, yy-30, yy+100)
        p.txt(rx-24, yy+35, "470 Ω", 16, anchor="rm")
        p.line([(rx, yy+100), (nx, yy+100), (nx, yy+30)])
        p.line([(nx, yy+30), (nx, pins[pin][1]), pins[pin]], 3)
        p.button_h(nx, gx, yy+30, "K1")
        p.ground(gx, yy+30)
    p.notes([
        ("图 6-10 原图芯片字样是 AT89C512，按原标保留；图 6-11 是 AT89C52。" if not two else "图 6-11：K1 接 INT0，K2 接 INT1；两路上拉阻值原图未标。"),
        "EA(31) 接 VCC；VCC(40)/GND(20) 原图未画连接、仅引脚桩；RST、XTAL1/2、ALE、PSEN 仅短引线，未补复位/晶振电路。",
        ("D0 标注 LED-YELLOW；D0–D7 阴极分别经 R7–R14=470 Ω 接 P1.0–P1.7。" if not two else "D0–D7 阴极分别经 R7–R14=470 Ω 接 P1.0–P1.7；D0 标注 LED-YELLOW。"),
    ], y=1480)
    p.save("fig6-11-int01.png" if two else "fig6-10-int0.png")


def make_timer_led():
    p = Page("图 7-13　例 7-1：定时中断控制 LED 闪亮", "D1–D8 公共端接 VCC，经 R2–R9=100 Ω 接 P1.0–P1.7，低电平点亮。", 3000, 1800)
    pins = draw_mcu40(p, 1900, 250, "U1　AT89C52", step=44, w=450)
    draw_led_bank(p, pins, 1900, "100 Ω", True, 2, lead_x=300, label_prefix="D",
                  label_note="D1–D8 原图以实心圆表示，未标 LED 符号极性",
                  label_overrides={i:f"D{i+1}" for i in range(8)},
                  solid_led=True, label_near_led=True)
    # Crystal and reset shown as separately named circuit nets to keep the 40-pin body readable.
    p.net_label(*pins[19], "XTAL1", "left")
    p.net_label(*pins[18], "XTAL2", "left")
    p.txt(740, 735, "晶振支路", 20, True)
    p.net_label(1120, 830, "XTAL1", "right")
    p.net_label(1120, 920, "XTAL2", "right")
    p.crystal_v(1120, 830, 920, "X1")
    p.cap_h(910, 1030, 830, "C1", "22 pF")
    p.line([(1030, 830), (1120, 830)])
    p.ground(910, 830)
    p.cap_h(910, 1030, 920, "C2", "22 pF")
    p.line([(1030, 920), (1120, 920)])
    p.ground(910, 920)
    # Reset schematic, connected to the U1 RST pin by its net name.
    p.net_label(*pins[9], "RST", "left")
    p.txt(740, 1190, "RST 复位网络", 20, True)
    p.line([(900, 1280), (1610, 1280)])
    p.net_label(1610, 1280, "RST", "right")
    p.vcc(960, 1185, "+5V")
    p.cap_v(960, 1185, 1280, "C3", "10 μF", polarized=True)
    p.resistor_v(1210, 1280, 1400, "R1", "10 kΩ")
    p.ground(1210, 1400)
    p.vcc(1335, 1360, "+5V")
    p.line([(1335, 1360), (1335, 1400)])
    p.button_h(1335, 1495, 1400, "")
    p.resistor_h(1495, 1690, 1400, "R10", "220 Ω")
    p.line([(1690, 1400), (1690, 1280)])
    supply_mcu_pin(p, pins, 31, "+5V")
    p.notes([
        "D1–D8 的原图画法未标极性；按其公共端接 VCC 的连线标示为阳极公共，不增添器件型号。",
        "X1 频率图未标；正文为 11.0592 MHz。C1=C2=22 pF，C3=10 μF，R1=10 kΩ，R10=220 Ω，R2–R9=100 Ω。",
        "EA(31) 接 VCC；ALE/PSEN 未接；VCC(40)/GND(20) 原图未画连接、仅引脚桩；复位按键未标位号。",
    ], y=1505)
    p.save("fig7-13-timer-led.png")


def make_dot_matrix():
    p = Page("图 5-14　例 5-8：74HC154 驱动 16×16 LED 点阵", "共阴极点阵；74HC154 译码行，74LS04 反相后选通。", 3600, 2300)
    # MCU at left, full 40-pin names.
    pins = draw_mcu40(p, 330, 360, "U1　AT89C52", step=42, w=455)
    # Route the EA supply below the closely spaced P0 and decoder labels.
    ex, ey = pins[31]
    p.line([(ex, ey), (ex+22, ey), (ex+22, ey+75), (ex+120, ey+75)])
    p.vcc(ex+120, ey+75, "+5V")
    for n, lab in [(19,"XTAL1"),(18,"XTAL2"),(9,"RST")]:
        p.txt(pins[n][0]-8, pins[n][1]-26, "短桩", 15, fill=GRAY, anchor="rm")
    # Decoder with address and enable pins left; Y0..Y15 on right.
    dx, dy, dw = 1050, 405, 420
    step = 49
    dh = 895
    p.d.rectangle((dx, dy, dx+dw, dy+dh), outline=BLACK, width=5, fill=WHITE)
    p.txt(dx+dw//2, dy+42, "U2　74HC154", 24, True, anchor="mm")
    p.txt(dx+dw//2, dy+76, "4-to-16 译码器", 17, fill=GRAY, anchor="mm")
    input_y = {"A":dy+170,"B":dy+245,"C":dy+320,"D":dy+395,"E1":dy+590,"E2":dy+670}
    for name, yy in input_y.items():
        p.line([(dx-55, yy), (dx, yy)], 3)
        p.txt(dx+15, yy, name, 19, anchor="lm")
        pin_no = {"A":"23","B":"22","C":"21","D":"20","E1":"脚号未标","E2":"脚号未标"}[name]
        p.txt(dx+58, yy, pin_no, 15, fill=GRAY, anchor="lm")
    for i in range(16):
        yy = dy+125+i*step
        p.line([(dx+dw, yy), (dx+dw+58, yy)], 3)
        p.txt(dx+dw-14, yy, f"Y{i}", 18, anchor="rm")
        p.txt(dx+dw+64, yy, str([1,2,3,4,5,6,7,8,9,10,11,13,14,15,16,17][i]), 15, fill=GRAY, anchor="lm")
    p.ground(dx-90, input_y["E2"])
    p.line([(dx-55, input_y["E1"]), (dx-90, input_y["E1"]), (dx-90, input_y["E2"]), (dx-55, input_y["E2"])])
    for i in range(4):
        mcu_pin = i+1
        label = "ABCD"[i]
        p.net_label(*pins[mcu_pin], label, "left")
        p.net_label(dx-55, input_y[label], label, "left")
    # Inverter bank. Input/output pin-number pairs follow the source photo;
    # the repeated pin numbering reflects unlabelled multi-package gates in the book.
    invx = 1780
    pair = [(1,2),(11,10),(5,6),(1,2),(3,4),(9,8),(13,12),(3,4),
            (5,6),(1,2),(11,10),(5,6),(13,12),(3,4),(9,8),(13,12)]
    row_top = dy+125
    for i in range(16):
        yy = row_top+i*step
        sx = dx+dw+58
        p.line([(sx, yy), (invx-40, yy)], 3)
        in_name = "L5*（应为 L6）" if i == 6 else f"L{i}"
        p.txt(1640, yy-18, f"{in_name}  ({pair[i][0]})", 15, anchor="mm")
        # Inverter triangle.
        p.d.polygon([(invx-40, yy-22),(invx-40,yy+22),(invx+20,yy)], fill=WHITE, outline=BLACK)
        p.d.ellipse((invx+20, yy-6, invx+32, yy+6), outline=BLACK, width=3, fill=WHITE)
        p.txt(invx+44, yy-20, str(pair[i][1]), 15, fill=GRAY, anchor="mm")
        p.line([(invx+32, yy), (2550, yy)], 3)
        p.txt(1920, yy-18, f"R{i}", 15, anchor="mm")
    # Matrix package: row and column terminal names, grouped with labelled nets.
    mx, my, mw, mh = 2620, 460, 540, 855
    p.d.rectangle((mx, my, mx+mw, my+mh), outline=BLACK, width=5, fill=WHITE)
    p.txt(mx+mw//2, my-45, "16×16 共阴极点阵", 24, True, anchor="mm")
    cell = 22
    grid_x, grid_y = mx+170, my+95
    for i in range(17):
        p.line([(grid_x+i*cell, grid_y),(grid_x+i*cell,grid_y+16*cell)], 1, fill=GRAY)
        p.line([(grid_x,grid_y+i*cell),(grid_x+16*cell,grid_y+i*cell)], 1, fill=GRAY)
    # Row pins R0..R15 align to inverter outputs; columns are named C0..C15.
    for i in range(16):
        yy = my+70+i*step
        # Matrix rows use the exact R0..R15 labels; inverter output nets lead here.
        p.line([(mx-70, yy), (mx, yy)], 3)
        p.txt(mx+12, yy, f"R{i}", 16, anchor="lm")
        p.dot(mx-70, yy)
    # Column endpoint labels on the matrix lower edge, with explicit bus mapping.
    for i in range(16):
        xx = mx+24+i*31
        p.line([(xx, my+mh), (xx, my+mh+42)], 2)
        p.txt(xx, my+mh+48, f"C{i}", 15, anchor="ma")
    # Pull-up resistor packs and exact MCU-to-column assignments via labelled nets.
    for bit in range(8):
        p.net_label(*pins[39-bit], f"C{bit}", "right")
        p.net_label(*pins[21+bit], f"C{8+bit}", "right")
    # RP1/RP2 representation: shared VCC rail and eight individual pull-up branches.
    for pack_i, ytop, cbase, order in [(1, 210, 0, list(range(8))),
                                       (2, 1340, 8, list(range(7,-1,-1)))]:
        bx0, bx1 = 1100, 1740
        p.d.rectangle((bx0, ytop, bx1, ytop+108), outline=BLACK, width=4, fill=WHITE)
        p.txt((bx0+bx1)//2, ytop+20, f"RP{pack_i}　RESPACK-8", 18, True, anchor="mm")
        bus_y = ytop+42
        p.line([(bx0+40, bus_y), (bx1-40, bus_y)], 2)
        p.vcc(bx0+10, bus_y, "+5V")
        p.line([(bx0+10, bus_y), (bx0+40, bus_y)], 2)
        for j, val in enumerate(order):
            xx = bx0+40+j*80
            p.line([(xx, bus_y),(xx, ytop+52)],2)
            p.d.rectangle((xx-10, ytop+52, xx+10, ytop+82), outline=BLACK, width=2, fill=WHITE)
            p.line([(xx, ytop+82),(xx, ytop+108)],2)
            p.line([(xx, ytop+108),(xx, ytop+140)],2)
            p.txt(xx, ytop+146, f"C{cbase+val}", 15, anchor="ma")
    p.notes([
        "P1.0–P1.3→74HC154 A(23)/B(22)/C(21)/D(20)；E1、E2 低有效接 GND（脚号原图未标）。Y0–Y15 脚号依次 1–11、13–17（无 12 脚输出）。",
        "RP1 pin1→VCC、pin2–9→P0.0–P0.7/C0–C7；RP2 pin1→VCC、pin2–9→P2.7–P2.0/C15–C8；阻值未标。",
        "原图把 L6 误印为 L5（图中标 L5*）；74LS04 门输入/输出脚号照图保留，原图未标封装数量/位号。",
        "点阵按 R0–R15、C0–C15 网络标号复现；物理脚序不清，原图一路将 L6 误印为 L5，未猜点阵物理脚号。",
    ], y=1570)
    p.save("fig5-14-dot-matrix.png")


def make_dac0832():
    p = Page("图 11-4　例 11-2：AT89C52 + DAC0832 波形发生器", "按原图分开绘制 MCU、DAC0832 与 741；电源/地符号统一。", 3600, 2300)
    pins = draw_mcu40(p, 330, 440, "U2　AT89C52", step=42, w=455)
    # Five function keys to ground.
    labels = ["正弦波", "方波", "三角波", "梯形波", "锯齿波"]
    for i, lab in enumerate(labels):
        yy = pins[i+1][1]
        p.net_label(*pins[i+1], f"P1.{i}", "left")
    # Key panel across the bottom-left, clearly showing five normally open switches to GND.
    ky = 1475
    for i, lab in enumerate(labels):
        y = ky+i*47
        p.button_h(420, 680, y, lab)
        p.line([(680, y), (760, y)])
        p.net_label(420, y, f"P1.{i}", "left")
    p.line([(760, ky), (760, ky+4*47), (760, ky+4*47+35)])
    p.ground(760, ky+4*47+35)
    p.txt(150, 1710, "P1.5–P1.7 未接", 18, fill=GRAY)
    # DAC0832 body with all 20 pins. Pin 1..10 left, 20..11 right.
    dx, dy, dw, step = 1380, 530, 560, 63
    dh = 70+10*step
    p.d.rectangle((dx, dy, dx+dw, dy+dh), outline=BLACK, width=5, fill=WHITE)
    p.txt(dx+dw//2, dy+36, "U1　DAC0832", 25, True, anchor="mm")
    left_names = {1:"CS",2:"WR1",3:"GND",4:"DI3",5:"DI2",6:"DI1",7:"DI0",8:"VREF",9:"RFB",10:"GND"}
    right_names = {20:"VCC",19:"ILE",18:"WR2",17:"XFER",16:"DI4",15:"DI5",14:"DI6",13:"DI7",12:"IOUT2",11:"IOUT1"}
    dacpins = {}
    for i in range(10):
        yy = dy+70+i*step
        n=i+1
        p.line([(dx-60,yy),(dx,yy)],3)
        p.txt(dx+15,yy,left_names[n],19,anchor="lm")
        p.txt(dx-70,yy,str(n),16,fill=GRAY,anchor="rm")
        dacpins[n]=(dx-60,yy)
        n=20-i
        p.line([(dx+dw,yy),(dx+dw+60,yy)],3)
        p.txt(dx+dw-15,yy,right_names[n],19,anchor="rm")
        p.txt(dx+dw+68,yy,str(n),16,fill=GRAY,anchor="lm")
        dacpins[n]=(dx+dw+60,yy)
    # P2 data paths use exact matched net labels to avoid false wire crossings.
    for bit in range(8):
        p.net_label(*pins[21+bit], f"P2.{bit}", "right")
        dn = 7-bit if bit <= 3 else 20-bit
        # P2.0..3 -> DI0..3; P2.4..7 -> DI4..7.
        pin_d = {0:7,1:6,2:5,3:4,4:16,5:15,6:14,7:13}[bit]
        p.net_label(*dacpins[pin_d], f"P2.{bit}", "left" if pin_d < 10 else "right")
    # Pull-up resistor pack lines R3..R10, each 10k to +5V and P2 bit.
    px0, py = 870, 360
    p.txt(px0+250, py-92, "R3–R10　各 10 kΩ 上拉", 20, True, anchor="mm")
    p.line([(px0, py), (px0+7*82, py)])
    for bit in range(8):
        xx = px0+bit*82
        p.dot(xx, py)
        p.resistor_v(xx, py, py+135)
        p.txt(xx, py+12, f"R{3+bit}", 14, anchor="mm")
        p.net_label(xx, py+135, f"P2.{bit}", "right")
    p.vcc(px0, py, "+5V")
    # Control connections from P3.2 and P3.6 to CS and WR1.
    for mcu_pin, dac_pin, name in [(12,1,"P32 / CS"),(16,2,"P36 / WR1")]:
        p.net_label(*pins[mcu_pin], name, "left")
        p.net_label(*dacpins[dac_pin], name, "left")
    # DAC grounds, control levels and supply.
    p.net_label(*dacpins[3], "GND", "left")
    p.net_label(*dacpins[10], "GND", "left")
    p.net_label(*dacpins[12], "GND / IOUT2", "right")
    p.net_label(*dacpins[17], "GND", "right")
    p.net_label(*dacpins[18], "GND", "right")
    p.net_label(*dacpins[19], "+5V", "right")
    p.net_label(*dacpins[20], "+5V", "right")
    p.net_label(*dacpins[9], "OUT / pin9", "left")
    p.net_label(*dacpins[8], "VREF / pin8", "left")
    # Reference network around RV1, Zener and C5.
    gx, gy = 2090, 1370
    p.txt(gx+210, gy-72, "RV1 / D1 / C5 网络", 20, True, anchor="mm")
    p.ground(gx+80, gy)
    p.resistor_v(gx+220, gy, gy+220, "RV1", "1 kΩ")
    p.line([(gx+80, gy),(gx+220,gy)])
    # Photo check: pin 8 (VREF) wire runs down to the RV1 wiper;
    # pin 9 (RFB) is only an "out" terminal stub, not tied to U3.
    wy = gy+110
    p.line([(gx+130, wy), (gx+194, wy)], 3)
    p.d.polygon([(gx+180,wy-11),(gx+180,wy+11),(gx+198,wy)], fill=BLACK)
    p.net_label(gx+130, wy, "VREF / pin8", "left")
    p.line([(gx+220,gy+220),(gx+520,gy+220)])
    # D1 zener: cathode at common GND rail, anode on lower node.
    p.d.line([(gx+360,gy),(gx+360,gy+84)], fill=BLACK, width=4)
    p.d.line([(gx+334,gy+84),(gx+386,gy+84)], fill=BLACK, width=4)
    p.line([(gx+360,gy+84),(gx+360,gy+220)])
    p.txt(gx+360, gy+246, "D1　MZPY5V1RL", 17, anchor="ma")
    p.cap_v(gx+460, gy, gy+220, "C5", "100 nF")
    p.ground(gx+460, gy)
    p.resistor_h(gx+520, gx+760, gy+220, "R12", "680 Ω")
    p.line([(gx+760,gy+220),(gx+760,gy+280)])
    p.vcc(gx+760, gy+280, "−12V")
    p.txt(gx+760, gy+320, "（RV1 上端 / C5 上端 / D1 阴极 / DAC GND 为公共地）", 17, fill=GRAY)
    # 741 output stage: the photo clearly shows pin 4 at -12 V and pin 5 to R11.
    ux, uy = 2930, 990
    # Triangle body; pin 3 at + input, pin 2 at - input, pin 6 output.
    p.d.polygon([(ux,uy-140),(ux,uy+140),(ux+230,uy)], outline=BLACK, fill=WHITE)
    p.txt(ux+110, uy-190, "U3　741", 23, True, anchor="mm")
    p.txt(ux+15, uy-48, "+", 26, True, anchor="mm")
    p.txt(ux+15, uy+47, "−", 26, True, anchor="mm")
    # IOUT2 to non-inverting input and common ground; IOUT1 to inverting input.
    p.net_label(*dacpins[12], "GND / IOUT2", "right")
    p.net_label(*dacpins[11], "IOUT1", "right")
    p.net_label(ux, uy-48, "GND / IOUT2", "left")
    p.net_label(ux, uy+47, "IOUT1", "left")
    p.txt(ux-95,uy-72,"3",16,fill=GRAY,anchor="rm")
    p.txt(ux-95,uy+24,"2",16,fill=GRAY,anchor="rm")
    # Pin 7 positive supply.
    p.line([(ux+100,uy-140),(ux+100,uy-250)])
    p.vcc(ux+100,uy-250,"+12V")
    p.txt(ux+105,uy-156,"7",16,fill=GRAY)
    # Pin 4 negative supply; pin 5 ties to the lower end of R11 in the photo.
    p.line([(ux+45,uy+140),(ux+45,uy+255),(ux+120,uy+255)])
    p.txt(ux+45,uy+166,"4",16,fill=GRAY,anchor="mm")
    p.line([(ux+120,uy+255),(ux+120,uy+300)])
    p.vcc(ux+120,uy+300,"−12V")
    p.line([(ux+105,uy+140),(ux+105,uy+230),(ux+355,uy+230)])
    p.txt(ux+135,uy+166,"5",16,fill=GRAY,anchor="mm")
    # Output pin 6 and R11 between output and pin 5 (as printed).
    out=(ux+230,uy)
    p.line([out,(ux+355,uy),(ux+355,uy+80)])
    p.dot(ux+355,uy)
    p.txt(ux+245,uy-35,"6",16,fill=GRAY)
    p.txt(ux+370,uy-5,"out → 示波器 A",18,True,anchor="lm")
    p.resistor_v(ux+355,uy+80,uy+230,"R11","4.7 kΩ")
    # Pins 1 and 8 are short open stubs.
    p.line([(ux+35,uy+140),(ux+35,uy+175)])
    p.line([(ux+70,uy+140),(ux+70,uy+175)])
    p.notes([
        "U2 P3.2/INT0(12)→DAC CS(1)，P3.6/WR(16)→WR1(2)；P2.0–P2.7→DI0–DI7，各经 R3–R10=10 kΩ 上拉；CS/WR1/WR2/XFER 为低有效。",
        "DAC pin 8（VREF）接 RV1 滑动端；pin 9（RFB）原图标 out、仅引出端子，未连 U3（按原照片核对）。",
        "U3：pin 7 接 +12 V；pin 4、pin 5 与 R11(4k7) 下端同接 −12 V；pin 6 输出 out 接示波器 A 端。",
        "U2 的 XTAL1/2、RST、PSEN、ALE、EA 仅短桩；VCC/GND 未画。U3 pin 1、8 原图未接。D1、RV1、C5、R12 连接按照片。",
    ], y=1930)
    p.save("fig11-4-dac0832.png")


def main():
    make_min_system()
    make_water_led()
    make_dot_matrix()
    make_lcd1602()
    make_interrupt(False)
    make_interrupt(True)
    make_timer_led()
    make_dac0832()
    print("Wrote 8 diagrams to diagrams/ and apk/assets/diagrams/")


if __name__ == "__main__":
    main()
