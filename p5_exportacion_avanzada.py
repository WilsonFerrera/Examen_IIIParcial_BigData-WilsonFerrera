# p5_exportacion_avanzada.py
import pandas as pd
import os
import re
from pathlib import Path

def clean_name_for_files(s):
    if not isinstance(s, str):
        s = str(s)
    # eliminar comillas, signos no válidos y normalizar espacios
    s = s.strip()
    # sustituir caracteres inválidos por underscore
    s = re.sub(r'[<>:"/\\|?*\']', '', s)
    # reemplazar secuencias de espacios por underscore
    s = re.sub(r'\s+', '_', s)
    # acortar si es muy largo
    return s

def map_product_simple(prod, productos_list):
    if not isinstance(prod, str):
        return None
    pl = prod.lower()
    for p in productos_list:
        pn = p.lower()
        if pn in pl or pl in pn:
            return p
    # token match
    for p in productos_list:
        for token in p.lower().split():
            if token in pl:
                return p
    return None

def main():
    ventas = pd.read_csv("ventas.csv")
    productos = pd.read_csv("productos.csv")

    # normalizacion sencilla
    ventas['Producto'] = ventas['Producto'].astype(str).str.strip()
    productos['Producto'] = productos['Producto'].astype(str).str.strip()
    productos_list = productos['Producto'].dropna().unique().tolist()

    # mapear productos como en otros scripts
    ventas['Producto_mapped'] = ventas['Producto'].apply(lambda p: map_product_simple(p, productos_list))
    ventas = ventas[ventas['Producto_mapped'].notna()].copy()
    # Reemplazar la columna original por la mapeada en vez de renombrar (evita columnas duplicadas)
    ventas['Producto'] = ventas['Producto_mapped']
    ventas.drop(columns=['Producto_mapped'], inplace=True)

    # convertir numericos
    ventas['Total'] = pd.to_numeric(ventas['Total'], errors='coerce').fillna(0)
    ventas['Precio_Unitario'] = pd.to_numeric(ventas.get('Precio_Unitario', ventas.get('PrecioUnitario')), errors='coerce').fillna(0)

    salida_base = Path("salidas")
    salida_base.mkdir(exist_ok=True)

    resumen_global = []

    # Agrupar por Producto
    for prod, group in ventas.groupby('Producto'):
        clean_prod = clean_name_for_files(prod)
        carpeta = salida_base / f"Producto={clean_prod}"
        carpeta.mkdir(parents=True, exist_ok=True)

        archivo_csv = carpeta / "archivo.csv"
        # Guardar CSV con datos del producto (limpiando columnas que pudieran contener comillas problemáticas)
        group.to_csv(archivo_csv, index=False)

        # Crear resumen.txt
        total_ventas = float(group['Total'].sum())
        cantidad_registros = int(len(group))
        precio_unitario_promedio = float(group['Precio_Unitario'].mean()) if cantidad_registros>0 else 0.0

        resumen_txt = (
            f"Producto: {prod}\n"
            f"Total de ventas del producto: {total_ventas:.2f}\n"
            f"Cantidad de registros: {cantidad_registros}\n"
            f"Precio Unitario promedio: {precio_unitario_promedio:.2f}\n"
        )
        with open(carpeta / "resumen.txt", "w", encoding="utf-8") as f:
            f.write(resumen_txt)

        # Añadir a resumen global
        resumen_global.append({
            'Producto': prod,
            'Total_Ventas': total_ventas,
            'Cantidad_Registros': cantidad_registros,
            'Precio_Unitario_Promedio': precio_unitario_promedio
        })

    # Guardar resumen global como CSV
    resumen_df = pd.DataFrame(resumen_global)
    resumen_df.to_csv(salida_base / "resumen_global_productos.csv", index=False)

    print(f"Exportación segmentada completada en la carpeta '{salida_base.resolve()}'")
    print("Se crearon subcarpetas por producto, resumen.txt en cada carpeta y resumen_global_productos.csv")

if __name__ == "__main__":
    main()
