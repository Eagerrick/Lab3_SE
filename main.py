import T_Display
import math
import gc

width = 240
height = 119

t = [5, 10, 20, 50]
v = [1, 2, 5, 10]

current_x = 1
current_y = 2

tft = T_Display.TFT()                              # Instancia um objeto da classe TFT

def draw_base():
    tft.display_set(tft.BLACK, 0, 0, 240, 135)
    tft.display_write_grid(0, 0, 240, 119, 10, 6, True)

    str1 = "t = %d ms/div" % t[current_x]
    str2 = "V = %d V/div" % v[current_y]

    tft.display_write_str(tft.Arial16, str1, 5, 135-16)
    tft.display_write_str(tft.Arial16, str2, 100, 135-16)
    tft.set_wifi_icon(240-16,135-16)

def read_and_draw():
    draw_base()

    fator = 1/29.3

    total_time = t[current_x] * 10
    pontos_adc = tft.read_adc(240, total_time)

    pontos_v = []

    global last_signal
    last_signal = pontos_v

    for n in pontos_adc:
        V = 0.00044028 * n + 0.091455
        V = V - 1
        V = V / fator
        pontos_v.append(V)

    x, y = [], []
    for i, volt in enumerate(pontos_v):
        x.append(i)
        y.append(round(59 + (volt * (119 / (6 * v[current_y])))))
    tft.display_nline(tft.YELLOW, x, y)

    return pontos_v, total_time

v_atual, t_atual = read_and_draw()

while tft.working():
    but = tft.readButton()

    if but == 11:
        v_atual, t_atual = read_and_draw()
    if but == 12:
        if last_signal:
            tft.send_mail(0.2/width, last_signal, "Lista de %d pontos em 0.2 segundos." % width, "ricardo.esteves.mauricio@tecnico.ulisboa.pt")
    if but == 21:
        current_y = (current_y + 1) % len(v)
        v_atual, t_atual = read_and_draw()
    if but == 22:
        current_x = (current_x + 1) % len(t)
        v_atual, t_atual = read_and_draw()
    gc.collect()