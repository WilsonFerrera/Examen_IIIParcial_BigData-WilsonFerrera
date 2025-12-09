# p2_inconsistencias.py
import pandas as pd
import numpy as np

def normalizar_colnames(df):
    cols = {c: c.strip() for c in df.columns}
    df.rename(columns=cols, inplace=True)
    if 'PrecioUnitario' in df.columns and 'Precio_Unitario' not in df.columns:
        df.rename(columns={'PrecioUnitario':'Precio_Unitario'}, inplace=True)
    return df

def main():
    ventas = pd.read_csv("ventas.csv")
    ventas = normalizar_colnames(ventas)

    # Asegurar conversiones numericas
    ventas['Cantidad'] = pd.to_numeric(ventas['Cantidad'], errors='coerce')
    ventas['Precio_Unitario'] = pd.to_numeric(ventas.get('Precio_Unitario', ventas.get('PrecioUnitario')), errors='coerce')
    ventas['Total'] = pd.to_numeric(ventas['Total'], errors='coerce')

    # Rellenar posibles NaN por promedio (misma regla del problema 1)
    for col in ['Cantidad','Precio_Unitario','Total']:
        ventas[col].fillna(ventas[col].mean(skipna=True), inplace=True)

    # Calcular Subtotal
    ventas['Subtotal'] = ventas['Cantidad'] * ventas['Precio_Unitario']

    # Comparar Subtotal vs Total y detectar inconsistencias > 5%
    # Evitamos división por cero: si Subtotal == 0, marcar inconsistencia si Total != 0
    ventas['Diff'] = ventas['Total'] - ventas['Subtotal']
    ventas['Error_Relativo'] = ventas.apply(lambda r: (r['Diff'] / r['Subtotal']) if r['Subtotal'] != 0 else (np.nan if r['Total']==0 else np.inf), axis=1)
    ventas['Error_Relativo_Abs'] = ventas['Error_Relativo'].abs()

    # Criterio > 5% (0.05)
    inconsistencias = ventas[ventas['Error_Relativo_Abs'] > 0.05].copy()

    # Exportar inconsistencias
    inconsistencias.to_csv("inconsistencias.csv", index=False)

    # Informes solicitados
    total_inconsistentes = len(inconsistencias)
    promedio_error_relativo = inconsistencias['Error_Relativo'].abs().mean() if total_inconsistentes > 0 else 0.0
    producto_mas_inconsistencias = None
    if total_inconsistentes > 0 and 'Producto' in inconsistencias.columns:
        producto_mas_inconsistencias = inconsistencias['Producto'].value_counts().idxmax()

    print(f"Total de registros inconsistentes: {total_inconsistentes}")
    print(f"Promedio del error relativo (abs) en inconsistencias: {promedio_error_relativo:.4f}")
    if producto_mas_inconsistencias is not None:
        print(f"Producto con más inconsistencias: {producto_mas_inconsistencias}")
    else:
        print("No se encontró producto con inconsistencias o no hay inconsistencias.")

    print("\nSe creó inconsistencias.csv con los registros detectados.")

if __name__ == "__main__":
    main()
