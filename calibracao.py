import T_Display
import math

tensoes_dc = [-10, -5, 0, 5, 10]   # tensões de calibração
medias_adc = []                     # aqui vamos guardar os valores médios do ADC

tft = T_Display.TFT()
tft.display_set(tft.BLACK, 0, 0, 240, 135)
tft.display_write_grid(0, 0, 160, 135, 10, 6, True)
tft.set_wifi_icon(240-16,135-16)

def media_amostras(num_amostras):
    soma = 0
    for n in range(num_amostras):
        pontos_adc = tft.read_adc(100, 50)  # 100 pontos cada leitura
        soma += sum(pontos_adc)
    media = soma / (num_amostras*100)
    return media

# Calibração
for vdc in tensoes_dc:
    tft.display_write_str(tft.Arial16, f"Coloque {vdc} V", 5, 10)
    input("Pressione Enter quando está estável...")  # pausa até colocar tensão
    media_adc = media_amostras(100)  # 100 amostras de 100 pontos = 10.000 pontos
    medias_adc.append(media_adc)
    tft.display_write_str(tft.Arial16, f"ADC médio: {media_adc:.2f}", 5, 30)

# Agora calculamos coeficientes da reta V = k*ADC + b
# Usamos fórmula da regressão linear simples
n = len(tensoes_dc)
soma_x = sum(medias_adc)
soma_y = sum(tensoes_dc)
soma_xy = sum([medias_adc[i]*tensoes_dc[i] for i in range(n)])
soma_x2 = sum([x**2 for x in medias_adc])

k = (n*soma_xy - soma_x*soma_y) / (n*soma_x2 - soma_x**2)
b = (soma_y - k*soma_x)/n

tft.display_write_str(tft.Arial16, f"Nova formula:", 5, 50)
tft.display_write_str(tft.Arial16, f"V = {k:.6f}*ADC + {b:.6f}", 5, 70)

print("Coeficiente k =", k)
print("Offset b =", b)