import pandas as pd
import numpy as np

# ---------------------------------------------------------
# Función para leer un CSV quitando columnas vacías
# (a veces Excel agrega columnas "Unnamed" sin contenido)
# ---------------------------------------------------------
def leer_csv_limpio(ruta):
    df = pd.read_csv(ruta, dtype=str)
    df = df.loc[:, ~df.columns.str.contains("Unnamed")]
    df.columns = df.columns.str.strip()   # eliminar espacios extra
    return df


# ---------------------------------------------------------
# Reemplaza valores inválidos en una columna numérica
# usando el promedio de la misma columna
# ---------------------------------------------------------
def corregir_numericos(df, columna):
    df[columna] = pd.to_numeric(df[columna], errors="coerce")
    promedio = df[columna].mean()
    df[columna].fillna(promedio, inplace=True)
    return df


def main():

    # -----------------------------------------------------
    # Lectura de archivos
    # -----------------------------------------------------
    ventas = leer_csv_limpio("ventas.csv")
    clientes = leer_csv_limpio("Clientes.csv")
    productos = leer_csv_limpio("productos.csv")

    # -----------------------------------------------------
    # Validación de productos mediante coincidencia parcial.
    # Esto es porque los nombres en ventas no siempre coinciden
    # al 100% con los del catálogo.
    # -----------------------------------------------------
    lista_productos = productos["Producto"].dropna().unique().tolist()

    def producto_valido(nombre):
        for p in lista_productos:
            if p.lower() in nombre.lower():   # si el nombre del catálogo aparece dentro del nombre de ventas
                return True
        return False

    ventas["Producto_Valido"] = ventas["Producto"].apply(producto_valido)
    ventas_valid = ventas[ventas["Producto_Valido"] == True]
    rechazados_producto = len(ventas) - len(ventas_valid)

    # -----------------------------------------------------
    # Validación de clientes
    # -----------------------------------------------------
    lista_clientes = clientes["Cliente"].dropna().unique().tolist()

    ventas_valid["Cliente_Valido"] = ventas_valid["Cliente"].apply(lambda c: c in lista_clientes)
    ventas_valid2 = ventas_valid[ventas_valid["Cliente_Valido"] == True]
    rechazados_cliente = len(ventas_valid) - len(ventas_valid2)

    # -----------------------------------------------------
    # Corrección de columnas numéricas
    # -----------------------------------------------------
    ventas_valid2 = corregir_numericos(ventas_valid2, "Cantidad")
    ventas_valid2 = corregir_numericos(ventas_valid2, "PrecioUnitario")
    ventas_valid2 = corregir_numericos(ventas_valid2, "Total")

    # -----------------------------------------------------
    # Unión con tabla de clientes
    # -----------------------------------------------------
    df_final = ventas_valid2.merge(
        clientes[["Cliente", "Ciudad", "Categoria_Cliente"]],
        on="Cliente",
        how="left"
    )

    # -----------------------------------------------------
    # Obtención de categoría e impuesto según producto.
    # Como los nombres no son exactos, se busca por coincidencia parcial.
    # -----------------------------------------------------
    def obtener_categoria(nombre):
        for p in lista_productos:
            if p.lower() in nombre.lower():
                fila = productos[productos["Producto"] == p].iloc[0]
                return fila["Categoria_Producto"]
        return None

    def obtener_impuesto(nombre):
        for p in lista_productos:
            if p.lower() in nombre.lower():
                fila = productos[productos["Producto"] == p].iloc[0]
                return fila["Impuesto"]
        return None

    df_final["Categoria_Producto"] = df_final["Producto"].apply(obtener_categoria)
    df_final["Impuesto"] = df_final["Producto"].apply(obtener_impuesto)

    # -----------------------------------------------------
    # Impresión del reporte final
    # -----------------------------------------------------
    print("------------------------------------------------------")
    print("REPORTE DE INTEGRACIÓN DE DATOS")
    print("------------------------------------------------------")
    print(f"Filas rechazadas por problema de producto: {rechazados_producto}")
    print(f"Filas rechazadas por cliente inexistente: {rechazados_cliente}")
    print(f"Filas finales después de la integración: {len(df_final)}")

    print("\nPrimeras 10 filas del resultado final:")
    print(df_final.head(10))


# Ejecución principal
if __name__ == "__main__":
    main()
