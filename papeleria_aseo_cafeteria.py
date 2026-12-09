import random
import sqlite3
from datetime import datetime, timedelta

CATALOGO = {
    "Papelería": {
        "Escritura": {
            "productos": ["Bolígrafo", "Lápiz", "Marcador permanente", "Resaltador", "Portaminas", "Micropunta", "Corrector líquido"],
            "marcas": ["Kilométrico", "BIC", "Faber-Castell", "Pelikan", "Sharpie", "Paper Mate", "Offi-Esco"],
            "variantes": ["Negro", "Azul", "Rojo", "Verde", "Amarillo", "Naranja", "Punta fina", "Punta media"],
            "presentaciones": ["Unidad", "Caja x 12", "Blíster x 3", "Blíster x 4", "Caja x 24"],
            "rango_precio": (1200, 45000),
            "iva": 19,
        },
        "Papel y Cuadernos": {
            "productos": ["Resma de papel", "Cuaderno argollado", "Block rayado", "Block cuadriculado", "Notas adhesivas", "Cartulina", "Sobre de manila"],
            "marcas": ["Reprograf", "Scribe", "Norma", "Post-it", "Chamex", "Report", "Primavera"],
            "variantes": ["Carta 75g", "Oficio 75g", "100 hojas", "80 hojas", "3x3 pulgadas", "Blanco", "Colores surtidos"],
            "presentaciones": ["Unidad", "Paquete x 500 hojas", "Taco x 100", "Paquete x 10", "Paquete x 25"],
            "rango_precio": (2500, 95000),
            "iva": 19,
        },
        "Archivo y Oficina": {
            "productos": ["Carpeta", "Legajador", "Cosedora", "Perforadora", "Clips", "Ganchos legajadores", "Cinta transparente", "Tijeras"],
            "marcas": ["Offi-Esco", "Norma", "3M", "Barrilito", "Artesco", "Tesa", "Bostitch"],
            "variantes": ["Tamaño Carta", "Tamaño Oficio", "Acordeón", "Metálica", "Estándar", "48mm x 40m", "7 pulgadas"],
            "presentaciones": ["Unidad", "Caja x 100", "Caja x 20", "Paquete x 12", "Rollo"],
            "rango_precio": (1800, 68000),
            "iva": 19,
        },
    },
    "Aseo y Limpieza": {
        "Desinfección y Pisos": {
            "productos": ["Blanqueador", "Desinfectante", "Limpia pisos", "Jabón líquido multiusos", "Alcohol antiséptico", "Amonio cuaternario", "Desengrasante"],
            "marcas": ["Blancox", "Fabuloso", "Limpido", "Familia", "Eterna", "Full Fresh", "Brilla King"],
            "variantes": ["Lavanda", "Limón", "Floral", "Original", "Al 70%", "Industrial", "Antibacterial"],
            "presentaciones": ["1000 ml", "2000 ml", "Galón 3785 ml", "Garrafa 20 Litros", "500 ml"],
            "rango_precio": (4500, 120000),
            "iva": 19,
        },
        "Papeles Institucionales": {
            "productos": ["Papel higiénico", "Toalla de manos", "Servilletas", "Pañuelos faciales", "Toalla de cocina"],
            "marcas": ["Familia Institucional", "Scott", "Tork", "Rosal", "Elite", "Suave"],
            "variantes": ["Doble hoja", "Hoja sencilla", "En Z", "En rollo", "Acolchado", "Blanco"],
            "presentaciones": ["Paca x 12 rollos", "Rollo x 250m", "Rollo x 500m", "Paquete x 150", "Caja x 24 paquetes"],
            "rango_precio": (8000, 160000),
            "iva": 19,
        },
        "Implementos de Aseo": {
            "productos": ["Escoba", "Trapero", "Recogedor", "Bolsa de basura", "Guantes de caucho", "Esponja abrasiva", "Paño microfibra"],
            "marcas": ["Eterna", "Task", "Scotch-Brite", "Vileda", "Fuller", "Genérico"],
            "variantes": ["Cerda suave", "Cerda dura", "Microfibra", "Industrial Negra", "Biodegradable Verde", "Talla M", "Talla L"],
            "presentaciones": ["Unidad", "Rollo x 10", "Rollo x 25", "Par", "Paquete x 3"],
            "rango_precio": (2000, 45000),
            "iva": 19,
        },
    },
    "Cafetería": {
        "Bebidas Calientes": {
            "productos": ["Café molido", "Café instantáneo", "Aromática", "Té negro", "Chocolate de mesa", "Capuchino instantáneo"],
            "marcas": ["Sello Rojo", "Colcafé", "Juan Valdez", "Águila Roja", "Hindú", "Jaibel", "Corona", "Luker"],
            "variantes": ["Tradicional", "Descafeinado", "Tostión media", "Frutos rojos", "Manzanilla", "Hierbabuena", "Clásico"],
            "presentaciones": ["250 g", "500 g", "1000 g", "Caja x 20 bolsitas", "Frasco 170 g", "Sobre x 18 g"],
            "rango_precio": (3500, 65000),
            "iva": 5,
        },
        "Endulzantes y Complementos": {
            "productos": ["Azúcar blanca", "Azúcar morena", "Endulzante dietético", "Crema no láctea", "Leche entera", "Leche deslactosada", "Galletas"],
            "marcas": ["Manuelita", "Incauca", "Splenda", "Coffee-Mate", "Alquería", "Colanta", "Saltín Noel", "Festival"],
            "variantes": ["Refinada", "Orgánica", "Stevia", "Original", "UHT", "Taco tradicional", "Integral"],
            "presentaciones": ["1000 g", "2500 g", "Caja x 100 sobres", "Frasco 400 g", "Caja x 12 litros", "Taco x 3"],
            "rango_precio": (4200, 58000),
            "iva": 5,
        },
        "Desechables": {
            "productos": ["Vaso desechable", "Mezclador", "Plato desechable", "Cuchara desechable", "Portacomidas"],
            "marcas": ["Darnel", "Wam", "Plásticos Mónaco", "Eco-Pack"],
            "variantes": ["4 oz", "7 oz", "9 oz", "Cartón biodegradable", "Plástico", "Madera", "Térmico"],
            "presentaciones": ["Paquete x 50", "Paquete x 100", "Paquete x 500", "Paquete x 20"],
            "rango_precio": (2800, 38000),
            "iva": 19,
        },
    },
}

UNIDADES_MEDIDA = ["UND", "PAQ", "CJA", "ROL", "GAL", "BLS"]
DEPENDENCIAS_ENTIDAD = [
    "Almacén Central", "Dirección Financiera", "Talento Humano",
    "Atención al Ciudadano", "Servicios Generales", "Planeación Institucional",
    "Control Interno", "Tecnologías de la Información"
]

def inicializar_bd(nombre_bd="inventario_entidad.db", cantidad_productos=250):
    """Crea la base de datos SQLite con catálogo de productos y movimientos realistas."""
    random.seed(42)  # Semilla fija para reproducibilidad académica
    conn = sqlite3.connect(nombre_bd)
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS movimientos")
    cursor.execute("DROP TABLE IF EXISTS productos")

    cursor.execute("""
        CREATE TABLE productos (
            codigo TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL,
            subcategoria TEXT NOT NULL,
            marca TEXT NOT NULL,
            presentacion TEXT NOT NULL,
            unidad_medida TEXT NOT NULL,
            iva INTEGER NOT NULL,
            stock_minimo INTEGER NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE movimientos (
            id_movimiento INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            codigo_producto TEXT NOT NULL,
            tipo_movimiento TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            costo_unitario REAL NOT NULL,
            dependencia TEXT NOT NULL,
            documento_soporte TEXT NOT NULL,
            FOREIGN KEY (codigo_producto) REFERENCES productos(codigo)
        )
    """)

    productos_generados = []
    nombres_usados = set()
    contador = 1

    while len(productos_generados) < cantidad_productos:
        categoria = random.choice(list(CATALOGO.keys()))
        subcategoria = random.choice(list(CATALOGO[categoria].keys()))
        info = CATALOGO[categoria][subcategoria]

        prod = random.choice(info["productos"])
        marca = random.choice(info["marcas"])
        variante = random.choice(info["variantes"])
        presentacion = random.choice(info["presentaciones"])

        nombre_completo = f"{prod} {marca} {variante} ({presentacion})"
        if nombre_completo in nombres_usados:
            continue

        nombres_usados.add(nombre_completo)
        prefijo = categoria[:3].upper()
        codigo = f"{prefijo}-{contador:04d}"
        unidad = random.choice(UNIDADES_MEDIDA)
        iva = info["iva"]
        stock_min = random.randint(10, 40)
        costo_base = round(random.uniform(*info["rango_precio"]), -2)

        productos_generados.append((
            codigo, nombre_completo, categoria, subcategoria,
            marca, presentacion, unidad, iva, stock_min, costo_base
        ))
        contador += 1

    # Insertar productos
    cursor.executemany("""
        INSERT INTO productos VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, [p[:9] for p in productos_generados])

    # Generar historial realista de entradas y salidas en 2026
    movimientos = []
    fecha_inicio = datetime(2026, 1, 10)

    for p in productos_generados:
        codigo, _, _, _, _, _, _, _, _, costo_base = p
        # 1. Entrada inicial (Compra / Inventario inicial)
        cant_inicial = random.randint(50, 150)
        movimientos.append((
            fecha_inicio.strftime("%Y-%m-%d"), codigo, "Entrada",
            cant_inicial, costo_base, "Almacén Central", f"FAC-{random.randint(1000,9999)}"
        ))
        saldo_simulado = cant_inicial

        # 2. Entre 3 y 8 movimientos posteriores por producto
        fecha_actual = fecha_inicio
        for _ in range(random.randint(3, 8)):
            fecha_actual += timedelta(days=random.randint(5, 35))
            if fecha_actual > datetime(2026, 12, 1):
                break

            if saldo_simulado < 20 or random.random() < 0.35:
                # Nueva compra (Entrada con ligera variación de precio)
                cant = random.randint(30, 100)
                nuevo_costo = round(costo_base * random.uniform(0.95, 1.08), -2)
                movimientos.append((
                    fecha_actual.strftime("%Y-%m-%d"), codigo, "Entrada",
                    cant, nuevo_costo, "Almacén Central", f"FAC-{random.randint(1000,9999)}"
                ))
                saldo_simulado += cant
            else:
                # Entrega a dependencia (Salida válida)
                cant = random.randint(5, min(35, saldo_simulado))
                dep = random.choice([d for d in DEPENDENCIAS_ENTIDAD if d != "Almacén Central"])
                movimientos.append((
                    fecha_actual.strftime("%Y-%m-%d"), codigo, "Salida",
                    cant, 0.0, dep, f"REQ-{random.randint(1000,9999)}"
                ))
                saldo_simulado -= cant

    cursor.executemany("""
        INSERT INTO movimientos (fecha, codigo_producto, tipo_movimiento, cantidad, costo_unitario, dependencia, documento_soporte)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, movimientos)

    conn.commit()
    conn.close()
    print(f"✅ Base de datos '{nombre_bd}' creada con {len(productos_generados)} productos y {len(movimientos)} movimientos.")

if __name__ == "__main__":
    inicializar_bd()