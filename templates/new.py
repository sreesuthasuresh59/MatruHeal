import tkinter as tk

def f_to_c():
    try:
        f = float(fahrenheit.get())
        c = (f - 32) * 5 / 9
        celsius.delete(0, tk.END)
        celsius.insert(0, round(c, 2))
    except ValueError:
        celsius.delete(0, tk.END)
        celsius.insert(0, "Invalid")

def c_to_f():
    try:
        c = float(celsius.get())
        f = (c * 9 / 5) + 32
        fahrenheit.delete(0, tk.END)
        fahrenheit.insert(0, round(f, 2))
    except ValueError:
        fahrenheit.delete(0, tk.END)
        fahrenheit.insert(0, "Invalid")

root = tk.Tk()
root.title("Temperature Converter")

tk.Label(root, text="Fahrenheit").grid(row=0, column=0, padx=10, pady=10)
tk.Label(root, text="Celsius").grid(row=0, column=1, padx=10, pady=10)

fahrenheit = tk.Entry(root)
fahrenheit.grid(row=1, column=0, padx=10, pady=10)
fahrenheit.insert(0, "32.0")

celsius = tk.Entry(root)
celsius.grid(row=1, column=1, padx=10, pady=10)
celsius.insert(0, "0.0")

tk.Button(root, text=">>>", command=f_to_c).grid(row=2, column=0, padx=10, pady=10)
tk.Button(root, text="<<<", command=c_to_f).grid(row=2, column=1, padx=10, pady=10)

root.mainloop()