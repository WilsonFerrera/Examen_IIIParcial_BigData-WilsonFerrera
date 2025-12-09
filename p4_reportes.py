import pandas as pd

def main():
    # Cargar archivos
    ventas = pd.read_csv("ventas.csv")
    productos = pd.read_csv("productos.csv")
    clientes = pd.read_csv("Clientes.csv")  # Asegúrate del nombre correcto

    # Normalizar columnas
    ventas.columns = ventas.columns.str.strip()
    productos.columns = productos.columns.str.strip()
    clientes.columns = clientes.columns.str.strip()

    # Asegurar tipos consistentes para claves de merge
    if 'Cliente' in ventas.columns:
        ventas['Cliente'] = ventas['Cliente'].astype(str).str.strip()
    if 'Producto' in ventas.columns:
        ventas['Producto'] = ventas['Producto'].astype(str).str.strip()

    if 'Cliente' in clientes.columns:
        clientes['Cliente'] = clientes['Cliente'].astype(str).str.strip()
    if 'Ciudad' in clientes.columns:
        clientes['Ciudad'] = clientes['Ciudad'].astype(str).str.strip()
    if 'Categoria_Cliente' in clientes.columns:
        clientes['Categoria_Cliente'] = clientes['Categoria_Cliente'].astype(str).str.strip()

    if 'Producto' in productos.columns:
        productos['Producto'] = productos['Producto'].astype(str).str.strip()
    if 'Categoria_Producto' in productos.columns:
        productos['Categoria_Producto'] = productos['Categoria_Producto'].astype(str).str.strip()

    # Renombrar si PrecioUnitario viene sin guion bajo
    if "PrecioUnitario" in ventas.columns:
        ventas.rename(columns={"PrecioUnitario": "Precio_Unitario"}, inplace=True)

    # Convertir valores a numéricos
    ventas["Cantidad"] = pd.to_numeric(ventas["Cantidad"], errors="coerce").fillna(0)
    ventas["Precio_Unitario"] = pd.to_numeric(ventas["Precio_Unitario"], errors="coerce").fillna(0)
    ventas["Total"] = pd.to_numeric(ventas["Total"], errors="coerce").fillna(0)

    # Enriquecer ventas con ciudad, categoría de cliente y categoría de producto
    df = ventas.merge(clientes[['Cliente', 'Ciudad', 'Categoria_Cliente']],
                      on='Cliente', how='left')
    df = df.merge(productos[['Producto', 'Categoria_Producto']],
                  on='Producto', how='left')

    # ----------------------------
    # AGRUPACIÓN PRINCIPAL
    # ----------------------------
    reporte = df.groupby(
        ['Cliente', 'Producto', 'Ciudad', 'Categoria_Cliente'],
        dropna=False
    ).agg(
        Total_Ventas=('Total', 'sum'),
        Promedio_Precio_Unitario=('Precio_Unitario', 'mean'),
        Cantidad_Compras=('Total', 'count')
    ).reset_index()

    # Ordenar como pide el enunciado
    reporte = reporte.sort_values(by=['Ciudad', 'Total_Ventas'],
                                  ascending=[True, False])

    # Exportar
    reporte.to_csv("reporte_multinivel.csv", index=False)

    # ----------------------------
    # CIUDAD CON MAYOR VOLUMEN TOTAL
    # ----------------------------
    ciudad_total = df.groupby("Ciudad")["Total"].sum().reset_index()

    if ciudad_total.empty:
        ciudad_mayor = None
        ciudad_mayor_val = 0.0
    else:
        ciudad_top = ciudad_total.sort_values("Total", ascending=False).iloc[0]
        ciudad_mayor = ciudad_top["Ciudad"]
        ciudad_mayor_val = ciudad_top["Total"]

    # ----------------------------
    # CLIENTE CON MAYOR VARIEDAD DE PRODUCTOS
    # ----------------------------
    variedad = df.groupby("Cliente")["Producto"].nunique().reset_index()

    if variedad.empty:
        cliente_mayor_variedad = None
        cant_variedad = 0
    else:
        cliente_top = variedad.sort_values("Producto", ascending=False).iloc[0]
        cliente_mayor_variedad = cliente_top["Cliente"]
        cant_variedad = cliente_top["Producto"]

    # Mostrar resultados
    print("Reporte multinivel generado: reporte_multinivel.csv")
    ciudad_mayor_str = ciudad_mayor if ciudad_mayor is not None else "N/A"
    print(f"Ciudad con mayor volumen total: {ciudad_mayor_str} (Total = {ciudad_mayor_val:.2f})")
    cliente_mayor_variedad_str = cliente_mayor_variedad if cliente_mayor_variedad is not None else "N/A"
    print(f"Cliente con mayor variedad de productos: {cliente_mayor_variedad_str} ({cant_variedad} productos distintos)")

if __name__ == "__main__":
    main()
