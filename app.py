import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date
import os
from papeleria_aseo_cafeteria import inicializar_bd, DEPENDENCIAS_ENTIDAD
from logica_kardex import cargar_catalogo, registrar_movimiento_bd, calcular_kardex_completo

st.set_page_config(page_title="Kardex Institucional - Papelería, Aseo y Cafetería", layout="wide")

# Generar BD automáticamente si no existe (ideal al desplegar en la nube)
if not os.path.exists("inventario_entidad.db"):
    inicializar_bd()

st.title("📦 Sistema de Control de Inventarios (Kardex Institucional)")
st.caption("Gestión de suministros de Papelería, Aseo y Cafetería — Método Costo Promedio Ponderado")

df_catalogo = cargar_catalogo()

# --- BARRA LATERAL: REGISTRO DE ENTRADAS Y SALIDAS ---
with st.sidebar:
    st.header("📝 Registrar Movimiento")
    with st.form("form_kardex", clear_on_submit=False):
        opciones_prod = df_catalogo["codigo"] + " | " + df_catalogo["nombre"]
        seleccion = st.selectbox("Producto:", options=opciones_prod)
        codigo_sel = seleccion.split(" | ")[0]

        f_fecha = st.date_input("Fecha del movimiento:", value=date.today())
        f_tipo = st.radio("Tipo de movimiento:", ["Entrada", "Salida"], horizontal=True)
        f_cant = st.number_input("Cantidad:", min_value=1, step=1, value=1)
        f_costo = st.number_input("Costo Unitario sin IVA ($ COP - solo Entradas):", min_value=0.0, step=500.0)
        f_dep = st.selectbox("Dependencia / Origen:", options=DEPENDENCIAS_ENTIDAD)
        f_doc = st.text_input("Documento Soporte (ej. FAC-4520 o REQ-890):")

        enviado = st.form_submit_button("Guardar en Kardex")

    # Mostrar validación fuera del formulario para garantizar visibilidad
    if enviado:
        ok, mensaje = registrar_movimiento_bd(
            str(f_fecha), codigo_sel, f_tipo, f_cant, f_costo, f_dep, f_doc
        )
        if ok:
            st.toast(f"✅ {mensaje}", icon="✅")
            st.success(f"✅ {mensaje}")
            st.rerun()
        else:
            st.toast(f"🚫 {mensaje}", icon="🚫")
            st.error(f"🚫 {mensaje}")

# --- CÁLCULO DEL KARDEX ---
df_kardex, df_resumen, alertas = calcular_kardex_completo()

for a in alertas:
    st.warning(a)

# --- INDICADORES PRINCIPALES (KPIs) ---
k1, k2, k3, k4 = st.columns(4)
subtotal_inv = df_resumen["Saldo Subtotal ($)"].sum()
total_iva_inv = df_resumen["Saldo con IVA ($)"].sum()
criticos = int((df_resumen["Estado Stock"] == "🔴 REPOSICIÓN URGENTE").sum())
total_uds = int(df_resumen["Saldo Cant."].sum())

k1.metric("Valor Inventario (Sin IVA)", f"${subtotal_inv:,.0f} COP")
k2.metric("Valor Inventario (Con IVA)", f"${total_iva_inv:,.0f} COP")
k3.metric("Existencias Totales", f"{total_uds:,} uds")
k4.metric("Productos en Alerta", f"{criticos} / {len(df_resumen)}")

st.divider()

# --- FILTROS ANALÍTICOS ---
f1, f2, f3 = st.columns(3)
with f1:
    cats = st.multiselect("Categoría:", options=df_resumen["Categoría"].unique(), default=df_resumen["Categoría"].unique())
with f2:
    subcats_disp = df_resumen[df_resumen["Categoría"].isin(cats)]["Subcategoría"].unique()
    subcats = st.multiselect("Subcategoría:", options=subcats_disp, default=subcats_disp)
with f3:
    prods_disp = df_resumen[df_resumen["Subcategoría"].isin(subcats)]["Producto"].unique()
    prod_tarjeta = st.selectbox("Consultar Tarjeta Kardex Individual:", options=["Todos los productos"] + list(prods_disp))

df_res_filt = df_resumen[(df_resumen["Categoría"].isin(cats)) & (df_resumen["Subcategoría"].isin(subcats))]
df_kar_filt = df_kardex[(df_kardex["Categoría"].isin(cats)) & (df_kardex["Subcategoría"].isin(subcats))]
if prod_tarjeta != "Todos los productos":
    df_kar_filt = df_kar_filt[df_kar_filt["Producto"] == prod_tarjeta]

# --- PESTAÑAS DE VISUALIZACIÓN Y REPORTES ---
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Análisis Ejecutivo",
    "📋 Tarjeta Kardex",
    "🚨 Alertas de Reposición",
    "🏢 Consumo por Dependencia"
])

with tab1:
    g1, g2 = st.columns(2)
    with g1:
        val_cat = df_res_filt.groupby("Categoría", as_index=False)["Saldo con IVA ($)"].sum()
        fig1 = px.pie(val_cat, names="Categoría", values="Saldo con IVA ($)", hole=0.4,
                      title="Participación Valorizada del Inventario por Categoría ($ COP)")
        st.plotly_chart(fig1, use_container_width=True)
    with g2:
        val_sub = df_res_filt.groupby(["Categoría", "Subcategoría"], as_index=False)["Saldo Subtotal ($)"].sum()
        fig2 = px.bar(val_sub, x="Subcategoría", y="Saldo Subtotal ($)", color="Categoría",
                      title="Valorización por Subcategoría (Sin IVA)", text_auto=".2s")
        st.plotly_chart(fig2, use_container_width=True)

with tab2:
    st.subheader(f"Movimientos Históricos — {prod_tarjeta}")
    st.dataframe(df_kar_filt, use_container_width=True, hide_index=True)
    st.download_button(
        "⬇️ Exportar Tarjeta Kardex (CSV)",
        data=df_kar_filt.to_csv(index=False).encode("utf-8"),
        file_name="kardex_institucional.csv",
        mime="text/csv"
    )

with tab3:
    st.subheader("Control de Stock Mínimo y Necesidades de Compra")
    solo_alertas = st.checkbox("Mostrar únicamente productos en 🔴 REPOSICIÓN URGENTE")
    df_alertas = df_res_filt[df_res_filt["Estado Stock"] == "🔴 REPOSICIÓN URGENTE"] if solo_alertas else df_res_filt
    st.dataframe(
        df_alertas[["Código", "Producto", "Categoría", "Unidad", "Saldo Cant.", "Stock Mínimo", "Costo Promedio ($)", "Saldo con IVA ($)", "Estado Stock"]],
        use_container_width=True,
        hide_index=True
    )

with tab4:
    st.subheader("Consumo de Insumos por Área de la Entidad")
    df_salidas = df_kar_filt[df_kar_filt["Movimiento"] == "Salida"]
    if not df_salidas.empty:
        consumo_dep = df_salidas.groupby(["Dependencia", "Categoría"], as_index=False)["Salida Valor ($)"].sum()
        fig3 = px.bar(consumo_dep, x="Dependencia", y="Salida Valor ($)", color="Categoría",
                      title="Costo de Suministros Entregados por Dependencia ($ COP)", barmode="group")
        st.plotly_chart(fig3, use_container_width=True)
    else:
        st.info("No hay salidas registradas para el filtro seleccionado.")
