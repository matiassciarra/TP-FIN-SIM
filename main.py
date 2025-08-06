import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import simpledialog
import openpyxl

PARAMS_DEF = {
    "lambda": 0.4,
    "x": 2.5,
    "A": 10,
    "L": 20,
    "t0": 0,
    "Q0": 0,
    "h": 0.01
}

def pedir_parametros(num_graficos, tfinal):
    root = tk.Tk()
    root.title("Parámetros de los gráficos")
    entries = []

    for i in range(num_graficos):
        frame = tk.LabelFrame(root, text=f"Gráfico {i+1}", padx=5, pady=5)
        frame.pack(padx=10, pady=5, fill="x")
        graf_entries = {}
        for key, val in PARAMS_DEF.items():
            tk.Label(frame, text=key).pack(side="left")
            e = tk.Entry(frame, width=6)
            e.insert(0, str(val))
            e.pack(side="left")
            graf_entries[key] = e
        entries.append(graf_entries)

    def obtener():
        parametros = []
        for graf in entries:
            _lambda = float(graf["lambda"].get())
            x = float(graf["x"].get())
            A = float(graf["A"].get())
            L = float(graf["L"].get())
            t0 = float(graf["t0"].get())
            Q0 = float(graf["Q0"].get())
            h = float(graf["h"].get())
            parametros.append((_lambda, x, A, L, t0, Q0, h, tfinal))
        root.parametros = parametros
        root.destroy()

    tk.Button(root, text="Graficar", command=obtener).pack(pady=10)
    root.mainloop()
    return getattr(root, "parametros", [])

def simular_excel(_lambda, x, A, L, t, Q, h, tfinal):
    t_values = []
    Q_values = []
    k1s, k2s, k3s, k4s = [], [], [], []
    while t <= tfinal:
        k1 = dQ(t, _lambda, x, A, L)
        k2 = dQ(t + h / 2, _lambda, x, A, L)
        k3 = dQ(t + h / 2, _lambda, x, A, L)
        k4 = dQ(t + h, _lambda, x, A, L)
        Qsiguiente = Q + (h / 6) * (k1 + 2 * k2 + 2 * k3 + k4)
        tsiguiente = t + h
        t_values.append(t)
        Q_values.append(Q)
        k1s.append(k1)
        k2s.append(k2)
        k3s.append(k3)
        k4s.append(k4)
        t = tsiguiente
        Q = Qsiguiente
    return t_values, Q_values, k1s, k2s, k3s, k4s

def dQ(t, _lambda, x, A, L):
    return _lambda * A * 100 * (L - x) * (20 - t) / (100 - x * t)


def exportar_excel(resultados, parametros):
    wb = openpyxl.Workbook()
    for i, (datos, params) in enumerate(zip(resultados, parametros)):
        t_values, Q_values, k1s, k2s, k3s, k4s = datos
        if i == 0:
            ws = wb.active
            ws.title = f'Grafico_{i+1}'
        else:
            ws = wb.create_sheet(title=f'Grafico_{i+1}')
        # Escribir parámetros usados
        ws.append(['Parámetro', 'Valor'])
        nombres = ['lambda', 'x', 'A', 'L', 't0', 'Q0', 'h', 'tfinal']
        for nombre, valor in zip(nombres, params):
            ws.append([nombre, valor])
        ws.append([])  # Fila vacía
        # Escribir tabla de datos
        ws.append(['t', 'Q', 'k1', 'k2', 'k3', 'k4'])
        for t, Q, k1, k2, k3, k4 in zip(t_values, Q_values, k1s, k2s, k3s, k4s):
            ws.append([t, Q, k1, k2, k3, k4])
    wb.save('resultados_graficos.xlsx')

# En tu main, pásale los parámetros:
def main():
    root = tk.Tk()
    root.withdraw()
    num_graficos = int(simpledialog.askstring("Cantidad", "¿Cuántos gráficos quieres comparar? (1-5)"))
    tfinal = float(simpledialog.askstring("Tiempo", "Ingrese el tiempo máximo para todos los gráficos"))
    root.destroy()
    parametros = pedir_parametros(num_graficos, tfinal)
    resultados_excel = []
    for i, p in enumerate(parametros):
        t_values, Q_values, k1s, k2s, k3s, k4s = simular_excel(*p)
        resultados_excel.append((t_values, Q_values, k1s, k2s, k3s, k4s))
        plt.plot(t_values, Q_values, label=f'Gráfico {i+1}', linewidth=1)
    exportar_excel(resultados_excel, parametros)
    plt.title('Comparación de Q para distintos parámetros')
    plt.xlabel('Tiempo (t)')
    plt.ylabel('Q')
    plt.legend()
    plt.grid()
    plt.show()


if __name__ == "__main__":
    main()