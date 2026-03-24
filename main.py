import T_Display
import math
# ola teste aaaa
def create_report():
    if not last_y:
        return

    # Converter pixels → tensão (teu eixo!)
    px_per_volt = height / (6 * v[current_y])
    volt_signal = [(py - height/2) / px_per_volt for py in last_y]

    # Tempo entre amostras
    delta_t = (t[current_x] * 10 / width) / 1000

    # Cálculos
    Vmax = max(volt_signal)
    Vmin = min(volt_signal)
    Vav = sum(volt_signal) / len(volt_signal)
    Vrms = math.sqrt(sum(val*val for val in volt_signal) / len(volt_signal))

    # Corpo do email (sem tabela — função já recebe os pontos!)
    corpo = f"""Relatório do sinal:

Forma de onda: {waveform}
Frequência: {frequencia} Hz

Vmax = {Vmax:.3f} V
Vmin = {Vmin:.3f} V
Vav  = {Vav:.3f} V
Vrms = {Vrms:.3f} V
"""

    # Enviar email
    tft.send_mail(
        delta_t,
        volt_signal,
        corpo,
        "ricardo.esteves.mauricio@tecnico.ulisboa.pt"
    )



width = 240
height = 119

tft = T_Display.TFT()
tft.display_set(tft.BLACK, 0, 0, 240, 135)
tft.display_write_grid(0, 0, 240, 119, 10, 6, True)

frequencia = 50
amplitude = 0
offset = 2
waveform = "Sinusoidal"

t = [5, 10, 20, 50]
v = [1, 2, 5, 10]
current_x = 1
current_y = 2

def generate_wave(width, height, freq, amplitude, x_scale_ms, y_scale_v, nx_div, ny_div, offset, waveform):
    x = []
    y = []

    px_per_volt = height / (ny_div * y_scale_v)
    ms_per_px = (x_scale_ms * nx_div) / width


    for n in range(width):
        t = n * ms_per_px / 1000
        if waveform == "Sinusoidal":
            volt = amplitude * math.sin(2 * math.pi * freq * t) + offset
        elif waveform == "Square wave":
            volt = amplitude * (1 if math.sin(2 * math.pi * freq * t) >= 0 else -1) + offset
        elif waveform == "Triangular":
            volt = (2 * amplitude / math.pi) * math.asin(math.sin(2 * math.pi * freq * t)) + offset
        else:
            volt = 0
        pixel = height/2 + px_per_volt*volt
        x.append(n)
        y.append(round(pixel))
    return x, y

def draw_dft():
    """Calcula e desenha o espectro da última onda gerada usando apenas math,
       com normalização e escalas conforme o enunciado."""
    
    if not last_y:
        return

    px_per_volt = height / (6 * v[current_y])
    volt_signal = [(height/2 - py) / px_per_volt for py in last_y]

    N = len(volt_signal)
    dt = (t[current_x] * 10 / width) / 1000

    mag_values = []
    for k in range(N // 2 + 1):
        re = 0.0
        im = 0.0
        for n in range(N):
            angle = 2 * math.pi * k * n / N
            re += volt_signal[n] * math.cos(angle)
            im -= volt_signal[n] * math.sin(angle)

        if k == 0 or k == N//2:
            magnitude = math.sqrt(re**2 + im**2) / N
        else:
            magnitude = 2 * math.sqrt(re**2 + im**2) / N

        mag_values.append(magnitude)

    px_per_volt_dft = height / (6 * v[current_y] * 2)
    y_pix = [height - int(m * px_per_volt_dft) for m in mag_values]

    x_pix = []
    for i in range(len(mag_values)-1):
        x_pix.append(i*2)
        x_pix.append(i*2+1)

    y_pix = y_pix[:-1]
    y_pix = [y_pix[i//2] for i in range(len(x_pix))]

    # Desenha FFT
    tft.display_set(tft.BLACK, 0, 0, 240, 135)
    tft.display_write_grid(0, 0, 240, 119, 10, 6, True)
    tft.display_nline(tft.CYAN, x_pix, y_pix)
    tft.set_wifi_icon(240 - 16, 135 - 16)
    tft.display_write_str(tft.Arial16, "FFT Spectrum", 5, 135 - 16)

x, y = generate_wave(width, height, frequencia, amplitude, t[current_x], v[current_y], 10, 6, offset, waveform)
last_y = y
tft.display_nline(tft.YELLOW, x, y)
tft.set_wifi_icon(240-16,135-16)

str1 = "t = %d ms/div" % t[current_x]
str2 = "V = %d V/div" % v[current_y]
tft.display_write_str(tft.Arial16, str1, 5, 135-16)
tft.display_write_str(tft.Arial16, str2, 100, 135-16)

while tft.working():              
    but=tft.readButton()
    if but!=tft.NOTHING:
        print("Button pressed:",but)
        if but==11:   
            frequencia = float(tft.win.ui.lineEdit.text())
            amplitude = float(tft.win.ui.lineEdit_2.text())
            offset = float(tft.win.ui.lineEdit_3.text())
            waveform = tft.win.ui.comboBox.currentText()

            x, y = generate_wave(width, height, frequencia, amplitude, 
                                 t[current_x], v[current_y], 10, 6, offset, waveform)
            last_y = y
            
            tft.display_set(tft.BLACK, 0, 0, 240, 135)
            tft.display_write_grid(0, 0, 240, 119, 10, 6, True)
            
            tft.display_nline(tft.YELLOW, x, y)
            tft.set_wifi_icon(240-16, 135-16)
            
            str1 = "t = %d ms/div" % t[current_x]
            str2 = "V = %d V/div" % v[current_y]
            tft.display_write_str(tft.Arial16, str1, 5, 135-16)
            tft.display_write_str(tft.Arial16, str2, 100, 135-16)
        if but==12:
            create_report()
        if but==21:                                     
            current_y += 1
            if current_y >= len(v):
                current_y = 0
            
            offset = float(tft.win.ui.lineEdit_3.text())
            frequencia = float(tft.win.ui.lineEdit.text())
            amplitude = float(tft.win.ui.lineEdit_2.text())
            waveform = tft.win.ui.comboBox.currentText()
            x, y = generate_wave(width, height, frequencia, amplitude,
                                t[current_x], v[current_y], 10, 6, offset, waveform)
            last_y = y

            tft.display_set(tft.BLACK, 0, 0, 240, 135)
            tft.display_write_grid(0, 0, 240, 119, 10, 6, True)

            tft.display_nline(tft.YELLOW, x, y)
            tft.set_wifi_icon(240-16, 135-16)

            str1 = "t = %d ms/div" % t[current_x]
            str2 = "V = %d V/div" % v[current_y]
            tft.display_write_str(tft.Arial16, str1, 5, 135-16)
            tft.display_write_str(tft.Arial16, str2, 100, 135-16)

        if but==22:
            current_x += 1
            if current_x >= len(t):
                current_x = 0
            
            offset = float(tft.win.ui.lineEdit_3.text())
            frequencia = float(tft.win.ui.lineEdit.text())
            amplitude = float(tft.win.ui.lineEdit_2.text())
            waveform = tft.win.ui.comboBox.currentText()
            x, y = generate_wave(width, height, frequencia, amplitude,
                                t[current_x], v[current_y], 10, 6, offset, waveform)
            last_y = y
            tft.display_set(tft.BLACK, 0, 0, 240, 135)
            tft.display_write_grid(0, 0, 240, 119, 10, 6, True)

            tft.display_nline(tft.YELLOW, x, y)
            tft.set_wifi_icon(240-16, 135-16)

            str1 = "t = %d ms/div" % t[current_x]
            str2 = "V = %d V/div" % v[current_y]
            tft.display_write_str(tft.Arial16, str1, 5, 135-16)
            tft.display_write_str(tft.Arial16, str2, 100, 135-16)

        if but==23:
            draw_dft()