# p3_distribuido.py
import pandas as pd
import numpy as np

def normalizar_colnames(df):
    cols = {c: c.strip() for c in df.columns}
    df.rename(columns=cols, inplace=True)
    if 'PrecioUnitario' in df.columns and 'Precio_Unitario' not in df.columns:
        df.rename(columns={'PrecioUnitario':'Precio_Unitario'}, inplace=True)
    return df

def impuesto_segun_total(total):
    if total < 5000:
        return round(total * 0.10, 2)
    elif 5000 <= total <= 20000:
        return round(total * 0.15, 2)
    else:
        return round(total * 0.18, 2)

def main():
    chunk_size = 1000
    total_final_global = 0.0
    ventas_por_producto = {}
    chunk_sums = {}
    chunk_index = 0

    # Usamos iterator de pandas para simular procesamiento distribuido
    for chunk in pd.read_csv("ventas.csv", chunksize=chunk_size):
        chunk = normalizar_colnames(chunk)
        chunk['Cantidad'] = pd.to_numeric(chunk['Cantidad'], errors='coerce').fillna(0)
        chunk['Precio_Unitario'] = pd.to_numeric(chunk.get('Precio_Unitario', chunk.get('PrecioUnitario')), errors='coerce').fillna(0)
        chunk['Total'] = pd.to_numeric(chunk['Total'], errors='coerce').fillna(0)

        # Subtotal
        chunk['Subtotal'] = chunk['Cantidad'] * chunk['Precio_Unitario']

        # Impuesto por fila según Total
        chunk['Impuesto'] = chunk['Total'].apply(impuesto_segun_total)

        # Total final por fila (Total + Impuesto)
        chunk['Total_Final_Fila'] = chunk['Total'] + chunk['Impuesto']

        # Acumular total global
        parcial_sum = chunk['Total_Final_Fila'].sum()
        total_final_global += parcial_sum

        # Acumular ventas por producto (usar nombre tal cual en ventas)
        for _, row in chunk.iterrows():
            prod = str(row.get('Producto', '')).strip()
            ventas_por_producto[prod] = ventas_por_producto.get(prod, 0.0) + float(row.get('Total', 0.0))

        # guardar suma del chunk para luego identificar el chunk con mayor contribución
        chunk_sums[chunk_index] = chunk['Total'].sum()
        chunk_index += 1

    # Top 5 productos más vendidos por monto
    top5 = sorted(ventas_por_producto.items(), key=lambda x: x[1], reverse=True)[:5]

    # Chunk con mayor contribución
    if chunk_sums:
        chunk_mayor = max(chunk_sums.items(), key=lambda x: x[1])
        chunk_mayor_idx, chunk_mayor_val = chunk_mayor
    else:
        chunk_mayor_idx, chunk_mayor_val = None, 0.0

    print(f"Total Final Global (suma Total + Impuesto): {total_final_global:.2f}")
    print("\nTop 5 productos más vendidos (por monto):")
    for prod, monto in top5:
        print(f"  {prod}: {monto:.2f}")

    if chunk_mayor_idx is not None:
        print(f"\nChunk con mayor contribución en ventas: chunk #{chunk_mayor_idx} con ventas = {chunk_mayor_val:.2f}")
    else:
        print("\nNo se procesaron chunks.")

if __name__ == "__main__":
    main()
