# ACNK Zom — Diagrama A/CNK vs A/NK

Programa con interfaz gráfica en español para el **diagrama ACNK**
(proporciones molares A/CNK vs A/NK) de clasificación de rocas ígneas
en metaluminosas, peraluminosas y peralcalinas, basado en los campos
de **Le Maitre (2020)**.

<p align="center">
  <img src="img/vista_previa_gui.png" width="49%" alt="Vista previa de la interfaz">
  <img src="img/vista_previa_mejoras.png" width="49%" alt="Vista previa con estilo personalizado">
</p>

## ¿Qué hace?

- **Clasificación ACNK** de rocas ígneas con los campos de
  Metaluminous, Peraluminous y Peralkaline (Le Maitre 2020).
- **Proporciones molares automáticas**: A = Al₂O₃, CaO* (COR, CaO
  menos Ca en feldespatos plagioclase), NK = Na₂O + K₂O, a partir de
  los óxidos presentes en la tabla.
- **Datos por grupo**: cada grupo (p. ej. serie I, II, III…) se dibuja
  con su propio color y marcador, y va a la leyenda.
- **Líneas divisorias** entre campos conmutables desde *Opciones*.
- **Base de datos editable** en la propia ventana (tabla tipo hoja de
  cálculo), con **deshacer/rehacer**, **edición con un solo clic**,
  **menú contextual** (clic derecho) para agregar o eliminar filas y
  columnas, y **agrupar/desagrupar**.
- **Diálogo de Estilo**: el grupo *Líneas* dirige las líneas divisorias
  y el grupo *Marcadores* dirige los puntos de datos (marcador, color,
  tamaño), con opción automática por grupo.
- **Exportar figura (PNG)** para el artículo o la práctica.
- Formatos de archivo: `.xlsx`, `.xls`, `.csv`, `.txt`, `.tsv`, `.dat`,
  `.tab` y `.json`.

## Instalación

### Opción A — Ejecutable (sin instalar nada)

- **Windows 10/11 (x64):** descarga `ACNKZom.exe` (artifacts de
  [Actions](../../actions/workflows/build.yml) o releases) y ejecútalo
  con doble clic.
- **Linux (x64):** descarga `ACNKZom`, dale permisos y ejecútalo:

  ```bash
  chmod +x ACNKZom
  ./ACNKZom
  ```

El ejecutable trae embebida la base de datos de ejemplo
(`data/muestras_mayores.xlsx`), así que arranca ya graficando.

### Opción B — Desde el código fuente

Requiere Python 3.10+ (Anaconda/Miniconda o del sistema):

```bash
pip install -r requirements.txt
python acnk_gui.py
```

## Compilar tu propio ejecutable

| Plataforma | Cómo |
|---|---|
| **Windows** | Doble clic en `build_exe.bat` (necesita Python en el PATH). Resultado: `dist\ACNKZom.exe` |
| **Linux/macOS** | `./build_exe.sh` (o `python -m PyInstaller ACNKZom.spec --noconfirm`). Resultado: `dist/ACNKZom` |
| **GitHub Actions** | Actions → *Build ACNK Zom* → *Run workflow* (o sube un tag `v*`): compila en runners de **Windows y Linux** a la vez y deja los dos binarios como artifacts descargables |

Los tres usan el mismo `ACNKZom.spec` (PyInstaller *onefile*, sin
consola, datos de ejemplo embebidos).

## Formato de los datos

La primera hoja/tabla debe tener:

- Una columna **`Grupo`** (o `Muestra`/`Sample`/`Id`/`Nombre`/`Rock`)
  para identificar las muestras y agruparlas.
- Columnas de óxidos en **wt %**: `SiO2`, `Al2O3`, `Fe2O3T`, `CaO`,
  `MgO`, `Na2O`, `K2O`, `TiO2`, `MnO`, `P2O5` y `LOI` (acepta mayúsculas
  y minúsculas indistintamente).
- **Mínimo indispensable:** `Al2O3`, `CaO`, `Na2O` y `K2O` (para
  calcular las proporciones molares A/CNK y A/NK).

Ejemplo (incluido en `data/muestras_mayores.xlsx`):

| Grupo | SiO2 | Al2O3 | Fe2O3T | CaO | MgO | Na2O | K2O | … |
|---|---|---|---|---|---|---|---|---|
| I | 47.2 | 15.1 | 9.8 | 9.9 | 5.4 | 2.6 | 0.7 | … |
| II | 52.3 | 16.0 | 7.9 | 8.1 | 2.6 | 4.2 | 1.4 | … |

## Tutorial

Guía completa paso a paso en [TUTORIAL.md](TUTORIAL.md): carga de
datos, edición de la tabla, menús, atajos de teclado, diálogo de
estilo, líneas divisorias y exportación.

## Referencias

- Le Maitre, R.W. (2020). *Igneous Rocks: A Classification and
  Glossary of Terms*. Cambridge.

## Origen y contacto

El script original del diagrama (`Diagrama ACNK.py`) fue escrito por el
autor durante sus clases de **Yacimientos Minerales** (Universidad de
Sonora), donde se usaba para el manejo de datos geoquímicos en las
prácticas. La versión con interfaz gráfica amplía ese script original.

**Contacto (profesor):**
Juan Manuel Hernández Cazares — juan.hernandez@unison.mx

## Licencia

[MIT](LICENSE) — Copyright (c) 2026 Juan M. Hernández C.