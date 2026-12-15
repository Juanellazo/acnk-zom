# Tutorial de ACNK Zom (Diagrama A/CNK vs A/NK)

Guía paso a paso de la interfaz gráfica. El programa abre con la base
de datos de ejemplo (`muestras_mayores.xlsx`) ya cargada y graficada.

## 1. La ventana

```
┌────────────────────────────────────────────────────────────┐
│ ACNK Zom                                             _  □  x│
├────────────────────────────────────────────────────────────┤
│ Archivo   Edicion   Opciones   Ayuda                       │
├────────────────────────────────────────────────────────────┤
│   muestras_mayores.xlsx                                    │
├───────────────────────┬────────────────────────────────────┤
│   Base de Datos       │    Visualización de datos          │
│  (tabla editable)     │                                    │
│                       │   (diagrama A/CNK vs A/NK)         │
└───────────────────────┴────────────────────────────────────┘
```

- **Panel izquierdo — Base de Datos:** tabla editable. Es la misma base
  que se grafica: lo que escribes aquí aparece en el diagrama.
- **Panel derecho — Visualización:** el diagrama ACNK.
- La barra gris bajo los menús muestra el archivo cargado.
- La división entre paneles se arrastra con el splitter central.

## 2. Cargar tus datos

**Archivo → Abrir datos...** (`Ctrl+O`)

Formatos aceptados: `.xlsx`, `.xls`, `.csv`, `.txt`, `.tsv`, `.dat`,
`.tab`, `.json`.

El programa reconoce las columnas automáticamente (sin mayúsculas ni
acentos de por medio):

- `Grupo` (o `Muestra`, `Sample`, `Id`, `Nombre`, `Rock`) identifica
  filas y agrupa puntos.
- Óxidos en wt %: `SiO2`, `Al2O3`, `Fe2O3T`, `CaO`, `MgO`, `Na2O`,
  `K2O`, `TiO2`, `MnO`, `P2O5`, `LOI`.
- **Mínimo indispensable:** `Al2O3`, `CaO`, `Na2O` y `K2O` (para
  calcular las proporciones molares A/CNK y A/NK).

> Si no hay columna `Grupo`, la primera columna se toma como Grupo.

**Archivo → Nueva base de datos (vacía)** (`Ctrl+N`) crea una tabla
nueva con las columnas de óxidos + `LOI` y una fila en blanco.

## 3. Editar la tabla

Todo se edita directo en la tabla:

- **Un solo clic** en una celda abre el editor (F2 y doble clic siguen
  funcionando).
- **Menú contextual** (clic derecho): Agregar fila, Agregar columna,
  Eliminar fila(s), Eliminar columna(s) — opera sobre la fila/columna
  bajo el cursor o la selección.
- **Edicion → Agregar fila / Agregar columna** (`Eliminar fila(s)` y
  `Eliminar columna(s)` hacen lo inverso, sobre las filas/columnas
  seleccionadas).
- **Edicion → Deshacer / Rehacer** (`Ctrl+Z` / `Ctrl+Y`): hasta 50
  pasos, incluyendo ediciones de celda y eliminaciones.
- **Edicion → Agrupar datos** ordena las filas por grupo (orden de
  primera aparición); **Desagrupar** restaura el orden anterior a
  agrupar.
- El diagrama se recalcula solo; si algo quedó a medias,
  **Archivo → Recalcular diagrama** (`Ctrl+R`).

## 4. Guardar

**Archivo → Guardar tabla como...** (`Ctrl+S`) — `.xlsx`, `.csv`,
`.json` o texto tabulado. El índice (Grupo/Muestra) se preserva.

## 5. El diagrama

- **Ejes:** A/NK horizontal vs A/CNK vertical.
- **Proporciones molares:** A = Al₂O₃, CaO* (COR), NK = Na₂O + K₂O,
  calculadas automáticamente a partir de los óxidos presentes.
- **Campos:** Metaluminous, Peraluminous y Peralkaline con sus líneas
  divisorias (A/CNK = 1.0 y la diagonal peralcalina).
- **Puntos:** un color y marcador por grupo (ciclo automático),
  leyenda con los grupos.

## 6. Líneas divisorias

**Opciones** — líneas divisorias y etiquetas de campo conmutables.
Desmarca las que estorben; el gráfico se actualiza al instante.

## 7. Diálogo de Estilo

**Edicion → Estilo...** (`Ctrl+E`), dos grupos de controles:

- **Líneas:** estilo (sólida/discontinua/punteada/trait), color y
  grosor — aplica a las líneas divisorias del diagrama.
- **Marcadores (puntos de datos):** marcador, color y tamaño — aplica
  solo a los puntos de datos. En *Automático (por grupo)* cada grupo
  recibe un color y marcador del ciclo; en *Ninguno* se ocultan.

Pulsa **Aplicar** para ver el resultado.

## 8. Exportar la figura

**Opciones → Exportar figura (PNG)...** — elige carpeta, nombre y
resolución. La figura se exporta como está en pantalla (campos,
líneas, grupos y leyenda).

## 9. Atajos de teclado

| Atajo | Acción |
|---|---|
| `Ctrl+N` | Nueva base de datos |
| `Ctrl+O` | Abrir datos |
| `Ctrl+S` | Guardar tabla como |
| `Ctrl+R` | Recalcular diagrama |
| `Ctrl+Q` | Salir |
| `Ctrl+Z` / `Ctrl+Y` | Deshacer / Rehacer |
| `Ctrl+E` | Diálogo de Estilo |

## 10. Ejecutar sin interfaz instalada (opcional)

```bash
# Linux
chmod +x ACNKZom && ./ACNKZom

# Windows: doble clic en ACNKZom.exe
```

Para compilar tu propia versión: `build_exe.bat` (Windows) o
`./build_exe.sh` (Linux), o bien el workflow de GitHub Actions que
compila en las dos plataformas. Detalles en el [README](README.md).