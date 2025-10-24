import tkinter as tk
import math # Se importa el módulo math para las funciones científicas

# --- 1. Variables Globales para el Estado de los Modos (Toggle F2 y F3) ---
modo_f2_activo = False
modo_f3_activo = False

# --- 2. Función Factorial (Propia) ---
# Debe manejar el factorial (!) que no está en math de la forma '!' para eval
def factorial(n):
    """Calcula el factorial de un número entero positivo n."""
    if n < 0:
        raise ValueError("Factorial no definido para números negativos")
    if n == 0 or n == 1:
        return 1
    result = 1
    for i in range(2, int(n) + 1):
        result *= i
    return result

# --- 3. Funciones de Conversión de Expresión ---
# Define la lógica para reemplazar las funciones en el string antes de eval()
def preparar_expresion(expresion):
    """
    Transforma strings como 'sin(' a 'math.sin(', '!' a 'factorial(', etc.
    para que eval() pueda entenderlas correctamente.
    """
    # Manejo del Factorial
    # Reemplaza 'N!' por 'factorial(N)' para que eval lo pueda usar
    # Se usa una regex simple para capturar dígitos antes del '!'
    import re
    def replace_factorial(match):
        # El grupo 1 es el número antes del !
        return f"factorial({match.group(1)})"

    # Permite números enteros o flotantes antes del '!'
    # Se manejan casos como '5!' o '10!'
    expresion = re.sub(r"(\d+(\.\d*)?)!", replace_factorial, expresion)


    # Reemplazos para el módulo math:
    expresion = expresion.replace("sin(", "math.sin(")
    expresion = expresion.replace("cos(", "math.cos(")
    expresion = expresion.replace("tan(", "math.tan(")
    expresion = expresion.replace("asin(", "math.asin(")
    expresion = expresion.replace("acos(", "math.acos(")
    expresion = expresion.replace("atan(", "math.atan(")
    expresion = expresion.replace("log(", "math.log10(") # log() -> logaritmo base 10
    expresion = expresion.replace("ln(", "math.log(") # ln() -> logaritmo natural (math.log con base 'e')
    expresion = expresion.replace("rad(", "math.radians(") # rad() -> grados a radianes
    expresion = expresion.replace("deg(", "math.degrees(") # deg() -> radianes a grados
    expresion = expresion.replace("cbrt(", "math.pow(,").replace(",", ",1/3)") # cbrt(x) -> math.pow(x, 1/3)
    expresion = expresion.replace("pi", "math.pi")
    expresion = expresion.replace("e", "math.e")
    expresion = expresion.replace("V(", "math.sqrt(") # Raiz cuadrada (ya existe)

    # Reemplazo de la potencia: 'x^y' a 'x**y'
    expresion = expresion.replace("^", "**")

    return expresion


# --- 4. Funciones de Toggle (F2 y F3) ---
def toggle_f2():
    global modo_f2_activo
    global modo_f3_activo
    modo_f2_activo = not modo_f2_activo
    # Desactiva F3 si F2 se activa y los modos no pueden estar simultáneamente activos.
    # El requisito indica que *pueden* activarse simultáneamente, por lo que no se desactiva el otro modo.
    actualizar_botones() # Refleja el estado en la apariencia del botón

def toggle_f3():
    global modo_f3_activo
    global modo_f2_activo
    modo_f3_activo = not modo_f3_activo
    # Desactiva F2 si F3 se activa y los modos no pueden estar simultáneamente activos.
    # El requisito indica que *pueden* activarse simultáneamente, por lo que no se desactiva el otro modo.
    actualizar_botones()

# --- 5. Función de Click Central Modificada (on_click) ---
def on_click(event):
    global modo_f2_activo, modo_f3_activo
    current_text = entry.get()
    button_text = event.widget.cget("text")
    
    # Manejo de los botones de modo F2 y F3
    if button_text == "F2":
        toggle_f2()
        return
    elif button_text == "F3":
        toggle_f3()
        return

    # ----------------------------------------------------
    # Manejo de la Lógica principal
    # ----------------------------------------------------

    # --- Botón de Igual (=) y Evaluación ---
    if button_text == "=":
        expresion_a_evaluar = current_text
        try:
            # 1. Preparar la expresión (reemplazar funciones)
            expresion_preparada = preparar_expresion(expresion_a_evaluar)
            
            # 2. Evaluación segura
            # El uso de 'eval' es peligroso en entornos no controlados.
            # Aquí se asume que solo se introducen expresiones matemáticas.
            result = eval(expresion_preparada)

            entry.delete(0, tk.END)
            # Manejo de resultados muy grandes o 'inf'/'nan' de math
            if isinstance(result, float) and (math.isinf(result) or math.isnan(result)):
                 entry.insert(tk.END, "Error")
            else:
                 entry.insert(tk.END, str(result))

        # 3. Manejo de Errores: Captura cualquier excepción de cálculo o sintaxis
        except Exception as e:
            # print(f"Error de cálculo: {e}") # Para depuración
            entry.delete(0, tk.END)
            entry.insert(tk.END, "Error")
    
    # --- Botón de Borrar (C) ---
    elif button_text == "C":
        entry.delete(0, tk.END)
    
    # --- Lógica de Botones Numéricos y Funciones ---
    else:
        # Lógica de mapeo de botones para los modos F2 y F3
        texto_a_insertar = button_text
        
        # Mapeo de botones numéricos a funciones/operadores/constantes
        mapeo_f2 = {
            "7": "sin(", "8": "cos(", "9": "tan(",
            "4": "asin(", "5": "acos(", "6": "atan(",
            "1": "log(", "2": "ln(", "3": "pi", "0": "e"
        }
        
        mapeo_f3 = {
            "7": "^(", "8": "V(", "9": "cbrt(",
            "4": "!", "5": "rad(", "6": "deg(",
            # 1, 2, 3, 0 se dejan como números o para otras funciones
        }
        
        es_numerico = button_text in "0123456789"
        
        if modo_f2_activo and es_numerico:
            if button_text in mapeo_f2:
                texto_a_insertar = mapeo_f2[button_text]
        
        elif modo_f3_activo and es_numerico:
            if button_text in mapeo_f3:
                texto_a_insertar = mapeo_f3[button_text]

        # Inserción del texto
        entry.insert(tk.END, texto_a_insertar)
        
        # Cierre automático de paréntesis si se insertó una función
        if texto_a_insertar.endswith('('):
            entry.insert(tk.END, ")") # Se inserta inmediatamente después de la función

# --- 6. Función para Actualizar la Apariencia de F2/F3 ---
def actualizar_botones():
    """Actualiza el color de los botones F2 y F3 para indicar el estado activo."""
    # Uso de la lista global de botones 'all_buttons'
    for btn in all_buttons:
        if btn.cget("text") == "F2":
            if modo_f2_activo:
                btn.config(bg="lightblue")
            else:
                btn.config(bg="SystemButtonFace") # Color por defecto
        elif btn.cget("text") == "F3":
            if modo_f3_activo:
                btn.config(bg="lightgreen")
            else:
                btn.config(bg="SystemButtonFace")

# --- Creación de la Ventana y la Interfaz ---
root = tk.Tk()
root.title("Calculadora Científica - Gemini")

entry = tk.Entry(root, font=("Helvetica", 20), justify='right')
entry.grid(row=0, column=0, columnspan=5, sticky="nsew", ipadx=8, ipady=8)

# Lista de botones, incluyendo F2 y F3
buttons = [
    "F2", "F3", "C", "(", ")",
    "7", "8", "9", "/", "V(",
    "4", "5", "6", "*", "^",
    "1", "2", "3", "-", "ln(",
    "0", ".", "=", "+", "log(",
]

# Crear y colocar los botones en la ventana
all_buttons = [] # Almacenar todos los botones para actualizar F2/F3
row = 1
col = 0
num_cols = 5 # Ahora son 5 columnas

for button_text in buttons:
    # Ajuste de tamaño para los botones C, F2, F3 y los operadores para mejor visibilidad
    if button_text in ["F2", "F3", "C", "(", ")", "/", "*", "-", "+", "=", "^", "V(", "ln(", "log("]:
        padding_x = 10
    else:
        padding_x = 20

    button = tk.Button(root, text=button_text, font=("Helvetica", 16), padx=padding_x, pady=10)
    button.grid(row=row, column=col, sticky="nsew")
    button.bind("<Button-1>", on_click)
    all_buttons.append(button) # Se añade a la lista
    
    col += 1
    if col >= num_cols:
        col = 0
        row += 1

# Asegurar que la cuadrícula se expanda correctamente
for i in range(num_cols):
    root.grid_columnconfigure(i, weight=1)
for i in range(row):
    root.grid_rowconfigure(i, weight=1)
root.grid_rowconfigure(0, weight=0) # Fila de entrada no se expande verticalmente

# Ejecutar el bucle principal
root.mainloop()