import T_Display
import math
import gc

width = 240
height = 119

t = [5, 10, 20, 50]
v = [1, 2, 5, 10]

current_x = 1
current_y = 2

tft = T_Display.TFT()

last_signal = []                              # Instancia um objeto da classe TFT

def draw_base():
    tft.display_set(tft.BLACK, 0, 0, 240, 135)
    tft.display_write_grid(0, 0, 240, 119, 10, 6, True)

    str1 = "t = %d ms/div" % t[current_x]
    str2 = "V = %d V/div" % v[current_y]

    tft.display_write_str(tft.Arial16, str1, 5, 135-16)
    tft.display_write_str(tft.Arial16, str2, 100, 135-16)
    tft.set_wifi_icon(240-16,135-16)

def draw_base_freq(f_div):
    tft.display_set(tft.BLACK, 0, 0, 240, 135)
    tft.display_write_grid(0, 0, 240, 119, 10, 6, True)

    str1 = "f = %d Hz/div" % int(f_div)
    str2 = "V = %d V/div" % (2 * v[current_y])

    tft.display_write_str(tft.Arial16, str1, 5, 135-16)
    tft.display_write_str(tft.Arial16, str2, 120, 135-16)

def read_and_draw():
    draw_base()

    fator = 1/29.3

    total_time = t[current_x] * 10
    pontos_adc = tft.read_adc(240, total_time)

    pontos_v = []

    global last_signal

    for n in pontos_adc:
        V = 0.00044028 * n + 0.091455
        V = V - 1
        V = V / fator
        pontos_v.append(V)
    
    last_signal = pontos_v

    x, y = [], []
    for i, volt in enumerate(pontos_v):
        x.append(i)
        y.append(round(59 + (volt * (119 / (6 * v[current_y])))))
    tft.display_nline(tft.YELLOW, x, y)

    return pontos_v, total_time

def draw_dft():
    global last_signal

    if not last_signal:
        return

    N = len(last_signal)
    half = N // 2

    # ----------------------------
    # DFT
    # ----------------------------
    Xss = []

    for k in range(half + 1):
        real = 0
        imag = 0

        for n in range(N):
            angle = 2 * math.pi * k * n / N
            real += last_signal[n] * math.cos(angle)
            imag -= last_signal[n] * math.sin(angle)

        mag = math.sqrt(real**2 + imag**2)

        # normalização teórica (enunciado)
        if k == 0 or k == half:
            Xss.append(mag / N)
        else:
            Xss.append(2 * mag / N)

    # ----------------------------
    # Expandir para 240 píxeis
    # ----------------------------
    pixels = []
    for k in range(half):
        pixels.append(Xss[k])
        pixels.append(Xss[k])

    pixels = pixels[:240]

    # ----------------------------
    # Escala horizontal (Nyquist)
    # ----------------------------
    total_time = t[current_x] * 10  # ms
    Fs = 240 / (total_time / 1000)  # Hz
    f_max = Fs / 2
    f_div = f_max / 10

    draw_base_freq(f_div)

    # ----------------------------
    # NORMALIZAÇÃO VISUAL (IMPORTANTE)
    # ----------------------------
    max_val = max(pixels) if max(pixels) != 0 else 1

    x = []
    y = []

    for i, val in enumerate(pixels):
        x.append(i)

        # altura proporcional (0 → 119)
        altura = int((val / max_val) * 119)

        # inverter eixo (origem no fundo)
        y_pixel = 119 - altura

        y.append(y_pixel)

    # ----------------------------
    # DESENHO
    # ----------------------------
    tft.display_nline(tft.GREEN, x, y)

# MAIN #

v_atual, t_atual = read_and_draw()

while tft.working():
    but = tft.readButton()

    if but == 11:
        v_atual, t_atual = read_and_draw()
    if but == 12:
        if last_signal:
            N = len(last_signal)
            delta_t = t_atual / 1000 / N  # tempo entre pontos em segundos

        # estatísticas
            Vmax = max(last_signal)
            Vmin = min(last_signal)
            Vav = sum(last_signal)/N
            Vrms = (sum([v**2 for v in last_signal])/N)**0.5

        # mensagem resumida
            msg = "Vmax=%.3f V, Vmin=%.3f V, Vav=%.3f V, Vrms=%.3f V" % (Vmax, Vmin, Vav, Vrms)
            tft.send_mail(0.2/width, last_signal, msg, "ricardo.esteves.mauricio@tecnico.ulisboa.pt")
    if but == 21:
        current_y = (current_y + 1) % len(v)
        v_atual, t_atual = read_and_draw()
    if but == 22:
        current_x = (current_x + 1) % len(t)
        v_atual, t_atual = read_and_draw()
    if but == 23:
        draw_dft()
    gc.collect()