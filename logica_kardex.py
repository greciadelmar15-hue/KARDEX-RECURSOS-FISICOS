import sqlite3
import pandas as pd
import numpy as np

DB_PATH = "inventario_entidad.db"

def obtener_conexion():
    return sqlite3.connect(DB_PATH)

def cargar_catalogo() -> pd.DataFrame:
    with obtener_conexion() as conn:
        return pd.read_sql_query("SELECT * FROM productos ORDER BY codigo", conn)

def cargar_movimientos() -> pd.DataFrame:
    query = """
        SELECT 
            m.id_movimiento, m.fecha, m.codigo_producto,
            p.nombre AS nombre_producto, p.categoria, p.subcategoria,
            p.marca, p.presentacion, p.unidad_medida, p.iva, p.stock_minimo,
            m.tipo_movimiento, m.cantidad, m.costo_unitario,
            m.dependencia, m.documento_soporte
        FROM movimientos m
        INNER JOIN productos p ON m.codigo_producto = p.codigo
        ORDER BY m.codigo_producto, m.fecha, m.id_movimiento
    """
    with obtener_conexion() as conn:
        df = pd.read_sql_query(query, conn)
    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    return df

def registrar_movimiento_bd(fecha: str, codigo: str, tipo: str, cantidad: int, costo_u: float, dependencia: str, documento: str) -> tuple[bool, str]:
    """Valida reglas de negocio antes de insertar en SQLite."""
    if cantidad <= 0:
        return False, "La cantidad debe ser mayor a cero."
    if tipo == "Entrada" and costo_u <= 0:
        return False, "Toda entrada debe tener un costo unitario mayor a $0."
    if not dependencia.strip() or not documento.strip():
        return False, "Debe especificar la dependencia y el documento soporte."

    # Validar saldo disponible si es una Salida
    if tipo == "Salida":
        df_mov = cargar_movimientos()
        df_prod = df_mov[df_mov["codigo_producto"] == codigo]
        entradas = df_prod[df_prod["tipo_movimiento"] == "Entrada"]["cantidad"].sum()
        salidas = df_prod[df_prod["tipo_movimiento"] == "Salida"]["cantidad"].sum()
        saldo_actual = entradas - salidas
        if cantidad > saldo_actual:
            return False, f"Saldo insuficiente: solo hay {int(saldo_actual)} unidades disponibles de {codigo}."

    with obtener_conexion() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO movimientos (fecha, codigo_producto, tipo_movimiento, cantidad, costo_unitario, dependencia, documento_soporte)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (fecha, codigo, tipo, int(cantidad), float(costo_u if tipo == "Entrada" else 0.0), dependencia.strip(), documento.strip().upper()))
        conn.commit()
    return True, "Movimiento guardado exitosamente en la base de datos."

def calcular_kardex_completo() -> tuple[pd.DataFrame, pd.DataFrame, list]:
    """Calcula el Kardex valorizado (Promedio Ponderado) y el estado actual por producto."""
    df = cargar_movimientos()
    if df.empty:
        return pd.DataFrame(), pd.DataFrame(), []

    registros = []
    alertas = []

    for codigo, grupo in df.groupby("codigo_producto", sort=False):
        saldo_cant = 0.0
        saldo_val = 0.0
        costo_prom = 0.0

        for _, r in grupo.iterrows():
            tipo = r["tipo_movimiento"]
            cant = float(r["cantidad"])
            costo_u = float(r["costo_unitario"])
            iva_pct = float(r["iva"]) / 100.0

            ent_cant, ent_val = 0.0, 0.0
            sal_cant, sal_val = 0.0, 0.0

            if tipo == "Entrada":
                ent_cant = cant
                ent_val = cant * costo_u
                saldo_cant += ent_cant
                saldo_val += ent_val
                costo_prom = saldo_val / saldo_cant if saldo_cant > 0 else 0.0
            elif tipo == "Salida":
                if cant > saldo_cant:
                    alertas.append(f"Inconsistencia histórica omitida en {codigo} el {r['fecha'].date()}: salida ({cant}) > saldo ({saldo_cant}).")
                    continue
                sal_cant = cant
                sal_val = cant * costo_prom
                saldo_cant -= sal_cant
                saldo_val -= sal_val

            registros.append({
                "Fecha": r["fecha"].strftime("%Y-%m-%d"),
                "Documento": r["documento_soporte"],
                "Código": codigo,
                "Producto": r["nombre_producto"],
                "Categoría": r["categoria"],
                "Subcategoría": r["subcategoria"],
                "Unidad": r["unidad_medida"],
                "IVA (%)": int(r["iva"]),
                "Dependencia": r["dependencia"],
                "Movimiento": tipo,
                "Entrada Cant.": int(ent_cant),
                "Entrada Valor ($)": round(ent_val, 2),
                "Salida Cant.": int(sal_cant),
                "Salida Valor ($)": round(sal_val, 2),
                "Saldo Cant.": int(saldo_cant),
                "Costo Promedio ($)": round(costo_prom, 2),
                "Saldo Subtotal ($)": round(saldo_val, 2),
                "Saldo con IVA ($)": round(saldo_val * (1 + iva_pct), 2),
                "Stock Mínimo": int(r["stock_minimo"])
            })

    df_kardex = pd.DataFrame(registros)
    df_resumen = df_kardex.groupby(["Código", "Producto", "Categoría", "Subcategoría", "Unidad", "IVA (%)"], as_index=False).last()
    df_resumen["Estado Stock"] = np.where(
        df_resumen["Saldo Cant."] <= df_resumen["Stock Mínimo"],
        "🔴 REPOSICIÓN URGENTE",
        "🟢 ÓPTIMO"
    )
    return df_kardex, df_resumen, alertas