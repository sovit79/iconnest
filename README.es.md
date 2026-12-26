<p align="center"><img src="docs/images/banner.png" alt="IconNest — un motor de búsqueda y clasificación que ordena los iconos del escritorio en cuadrículas por monitor" width="100%"/></p>

<h1 align="center">IconNest — Clasificador y organizador de iconos de escritorio</h1>

<p align="center">
  <a href="README.md">한국어</a> ·
  <a href="README.en.md">English</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.es.md">Español</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/platform-Windows-0ea5e9" alt="Platform: Windows"/>
  <img src="https://img.shields.io/badge/license-Proprietary-22d3ee" alt="License: Proprietary"/>
  <img src="https://img.shields.io/badge/languages-33-f59e0b" alt="33 UI languages"/>
  <a href="https://github.com/sovit79/iconnest/releases"><img src="https://img.shields.io/github/v/release/sovit79/iconnest?color=FF8C1A&label=release" alt="Release"/></a>
</p>

IconNest lee el **ListView real del escritorio** en Windows, escanea cada icono, lo clasifica automáticamente (juegos / programas / documentos / medios / comprimidos / carpetas) y los agrupa por monitor. Los archivos no se mueven — solo cambian las coordenadas del icono, y deshacer siempre está disponible.

> **💜 Apóyame por $0.99** — el instalador es **gratis para todos** desde las [Releases](https://github.com/sovit79/iconnest/releases) de este repo. Si la app te gusta, considera comprarla por [$0.99 en Microsoft Store](https://apps.microsoft.com/detail/9NXLTNRFBF19). Versión gratis y de pago son 100% idénticas en funciones; la compra financia desarrollo y actualizaciones.

- Microsoft Store: https://apps.microsoft.com/detail/9NXLTNRFBF19 *(activo tras aprobación)*
- Página web: https://sovit79.github.io/iconnest/
- Política de privacidad: https://gist.github.com/sovit79/3b83b223400a22b45cf51ac18502532e
- Releases (instalador gratis): https://github.com/sovit79/iconnest/releases

## ⬇️ Descarga e instalación (Windows 10/11 x64)

| Archivo | Tamaño | Cuándo usarlo |
|---|---|---|
| **[IconNest-Setup-1.2.1.exe](https://github.com/sovit79/iconnest/releases/download/v1.2.1/IconNest-Setup-1.2.1.exe)** | 15.7 MB | Instalación normal — recomendada |
| [IconNest_1.2.1_x64.msix](https://github.com/sovit79/iconnest/releases/download/v1.2.1/IconNest_1.2.1_x64.msix) | 21.0 MB | Si necesitas el paquete MSIX |

1. Descarga el exe y ejecútalo. Si aparece el aviso de SmartScreen, pulsa **Más información → Ejecutar de todos modos** (el certificado de firma aún es nuevo, por eso avisa)
2. Next → Install. Se instala en `%LOCALAPPDATA%\Programs\IconNest` y **no necesita permisos de administrador**
3. Ábrela y pulsa **Ctrl+Alt+I** o clic derecho en el icono de la bandeja → ordenar ahora

Verificar la suma de comprobación (PowerShell):
```powershell
Get-FileHash "$env:USERPROFILE\Downloads\IconNest-Setup-1.2.1.exe" -Algorithm SHA256
# 94cfc21baff5188140d83abb1c29b1b1445f7a2ad451ffb51e42b10bea8ceb61
```

## ☕ Patrocina (Solana)

```
7ezFFRe8fvEPPFySXcgUZoh9sHWN7De7gDCEVceVgDGm
```

Una sola dirección recibe SOL, USDC y USDT (red SPL). Enviar por **cualquier red no SPL es irrecuperable**, y quien cite otra dirección es un estafador. La mejor sigue siendo la compra en la Store; la cripto, en segundo lugar.

## Capturas

<p align="center"><img src="shots/hero.png" alt="IconNest hero" width="900"/></p>

| Escritorio clasificado (columnas juegos/programas/documentos) | Ventana principal (columna de evidencia + insignias ⌕web) |
|---|---|
| <img src="shots/store_01_desktop.png" alt="Escritorio ordenado" width="460"/> | <img src="shots/store_02_window.png" alt="Ventana principal" width="460"/> |
| **Diálogo de asignación por monitor** | **Cambio en vivo entre 33 idiomas** |
| <img src="shots/store_03_assign.png" alt="Asignación de pantalla" width="460"/> | <img src="shots/store_04_language.png" alt="Selector de idioma" width="460"/> |

| | Ordenadores comunes | IconNest |
|---|---|---|
| Sabe *qué* es un icono | ✕ (solo nombre/extensión) | ✓ info de versión PE + registro de instalación + destino de accesos + búsqueda web |
| Juego vs launcher | ✕ | ✓ (cliente Steam = programa, steam:// = juego) |
| Estrategia multi-monitor | cuadrícula plana | auto / juntar en una pantalla / **asignación por categoría** |
| Transparencia | ninguna | columna de evidencia (regla/caché/web + puntaje), insignia `⌕web` |
| Deshacer | limitado | snapshot completo |
| Idiomas | — | **33 idiomas**, detección automática del sistema, cambio en vivo |

```
escanear → clasificar (caché) → [refuerzo web] → decisión de pantalla/layout → aplicar → (deshacer)
```

## Tienda y licencia

Activos de publicación: [STORE.md](STORE.md). El código es propietario (todos los derechos reservados) — el código se publica solo para consulta y referencia; copiar, modificar, redistribuir, revender o crear obras derivadas requiere permiso previo por escrito. **El nombre IconNest y la ficha de pago en Microsoft Store son independientes del código.** Si la app te resultó útil, comprarla una vez en la Store es el mejor agradecimiento.

Relacionados: [GridTile](https://github.com/sovit79/gridtile) · [session-tracker](https://github.com/sovit79/session-tracker)
