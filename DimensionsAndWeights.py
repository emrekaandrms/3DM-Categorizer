"""
3DM Boyut ve Ağırlık Hesaplayıcı

Amaç:
- .3dm dosyalarındaki geometriyi okuyup toplam eksen hizalı bounding box boyutlarını (X/Y/Z),
  ayrıca uzunluk/genişlik/yükseklik (sıralı) değerlerini hesaplamak.
- Kapalı katılar için (Brep/Extrusion/Mesh) kesin hacmi hesaplamak, gerekirse bbox tabanlı
  yaklaşık hacim (doluluk oranı ile) üretmek.
- Malzeme yoğunluğu (g/cm^3) ile ağırlık (gram) hesaplamak.

Bağımlılıklar:
- rhino3dm (zorunlu)
- rhinoinside (isteğe bağlı; Rhino yüklüyse daha sağlam hacim hesabı için)

Komut satırı kullanımı:
  python DimensionsAndWeights.py --input "C:\\Klasor" --density-preset silver_925 --csv sonuc.csv
  python DimensionsAndWeights.py --input "C:\\dosya.3dm" --density 15.6 --approx-fill 0.55 --use-rhinoinside

Notlar:
- Birçok mücevher modeli kapalı katı olmayabilir. Bu durumda kesin hacim hesaplanamaz.
  İsterseniz bbox hacmi x doluluk oranı ile yaklaşık hesap yapılır.
- Birim dönüştürme otomatik yapılır. Tüm çıktılar mm ve gram cinsindendir.
"""

from __future__ import annotations

import os
import sys
import csv
import math
import argparse
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any, List, Tuple

import rhino3dm


# -----------------------------
# Yoğunluk ön ayarları (g/cm^3)
# -----------------------------
DENSITY_PRESETS: Dict[str, float] = {
    # Değerler yaklaşık ortalamalardır
    "gold_24k": 19.32,
    "gold_22k": 17.7,
    "gold_18k": 15.6,
    "gold_14k": 13.0,
    "silver_925": 10.49,
    "platinum": 21.45,
    "bronze": 8.8,
    "steel": 7.85,
}


# ----------------------------------
# Birim dönüşümleri (model -> mm)
# ----------------------------------
def unit_scale_to_mm(unit_system: int) -> float:
    """Verilen Rhino UnitSystem değerini mm'ye çevirme katsayısı üretir."""
    try:
        us = rhino3dm.UnitSystem
        mapping = {
            us.Microns: 0.001,
            us.Millimeters: 1.0,
            us.Centimeters: 10.0,
            us.Decimeters: 100.0,
            us.Meters: 1000.0,
            us.Kilometers: 1_000_000.0,
            us.Inches: 25.4,
            us.Feet: 304.8,
            us.Yards: 914.4,
            us.Miles: 1_609_344.0,
        }
        return mapping.get(unit_system, 1.0)
    except Exception:
        return 1.0


def unit_system_to_str(unit_system: int) -> str:
    try:
        # rhino3dm.UnitSystem is an enum; str() gives like 'UnitSystem.Millimeters'
        name = str(rhino3dm.UnitSystem(unit_system))
        if "." in name:
            return name.split(".")[-1]
        return name
    except Exception:
        return "Unknown"


# -------------------------------------------------------
# Veri modeli: tek dosya için boyut/hacim/ağırlık sonucu
# -------------------------------------------------------
@dataclass
class FileDimWeight:
    file: str
    unit_system: str
    bbox_x_mm: float
    bbox_y_mm: float
    bbox_z_mm: float
    length_mm: float
    width_mm: float
    height_mm: float
    volume_mm3: Optional[float]
    volume_method: str
    density_g_cm3: Optional[float]
    weight_g: Optional[float]
    objects_total: int
    solids_count: int
    meshes_count: int
    breps_count: int
    extrusions_count: int
    notes: str


def _bbox_union(current: Optional[rhino3dm.BoundingBox], new_bbox: Optional[rhino3dm.BoundingBox]) -> Optional[rhino3dm.BoundingBox]:
    if current is None:
        return new_bbox
    if new_bbox is None:
        return current
    try:
        # BoundingBox.Union exists in RhinoCommon, rhino3dm provides static Union(a,b)
        return rhino3dm.BoundingBox.Union(current, new_bbox)
    except Exception:
        # Manual union fallback
        try:
            min_x = min(current.Min.X, new_bbox.Min.X)
            min_y = min(current.Min.Y, new_bbox.Min.Y)
            min_z = min(current.Min.Z, new_bbox.Min.Z)
            max_x = max(current.Max.X, new_bbox.Max.X)
            max_y = max(current.Max.Y, new_bbox.Max.Y)
            max_z = max(current.Max.Z, new_bbox.Max.Z)
            return rhino3dm.BoundingBox(min_x, min_y, min_z, max_x, max_y, max_z)
        except Exception:
            return current


def _try_get_bbox(geom: Any) -> Optional[rhino3dm.BoundingBox]:
    try:
        if hasattr(geom, "GetBoundingBox"):
            try:
                return geom.GetBoundingBox(True)
            except TypeError:
                try:
                    return geom.GetBoundingBox(None)
                except TypeError:
                    return geom.GetBoundingBox()
        if hasattr(geom, "BoundingBox"):
            return geom.BoundingBox
    except Exception:
        return None
    return None


def _try_compute_volume_rhino3dm(geom: Any) -> Optional[float]:
    """Mümkünse rhino3dm ile hacim (model biriminde^3) hesaplar."""
    try:
        # Brep
        if isinstance(geom, rhino3dm.Brep):
            try:
                vmp = rhino3dm.VolumeMassProperties.Compute(geom)
                if vmp and hasattr(vmp, "Volume"):
                    return float(vmp.Volume)
            except Exception:
                pass
        # Extrusion -> Brep'e çevir
        if isinstance(geom, rhino3dm.Extrusion):
            try:
                brep = geom.ToBrep(True)
            except TypeError:
                try:
                    brep = geom.ToBrep()
                except Exception:
                    brep = None
            if brep is not None:
                try:
                    vmp = rhino3dm.VolumeMassProperties.Compute(brep)
                    if vmp and hasattr(vmp, "Volume"):
                        return float(vmp.Volume)
                except Exception:
                    pass
        # Mesh (kapalı ise)
        if isinstance(geom, rhino3dm.Mesh):
            try:
                # Bazı sürümlerde VolumeMassProperties.Compute(mesh) destekli
                vmp = rhino3dm.VolumeMassProperties.Compute(geom)
                if vmp and hasattr(vmp, "Volume"):
                    return float(vmp.Volume)
            except Exception:
                pass
    except Exception:
        return None
    return None


_RHINOINSIDE_LOADED = False


def _ensure_rhinoinside_loaded() -> Tuple[bool, Optional[Any], Optional[Any]]:
    """Rhino.Inside'i yükler. (Windows + Rhino kurulu olmalı)
    Returns: (ok, RhinoModule, RhinoGeomModule)
    """
    global _RHINOINSIDE_LOADED
    if _RHINOINSIDE_LOADED:
        try:
            import Rhino  # type: ignore
            return True, Rhino, Rhino.Geometry
        except Exception:
            return False, None, None
    try:
        import rhinoinside  # type: ignore
        rhinoinside.load()
        import Rhino  # type: ignore
        _RHINOINSIDE_LOADED = True
        return True, Rhino, Rhino.Geometry
    except Exception:
        return False, None, None


def _try_compute_with_rhinoinside(file_path: str) -> Tuple[Optional[rhino3dm.BoundingBox], Optional[float], Dict[str, int]]:
    """Rhino.Inside (RhinoCommon) ile bbox ve hacim toplamı hesaplar."""
    ok, Rhino, RGeom = _ensure_rhinoinside_loaded()
    if not ok or Rhino is None:
        return None, None, {}
    try:
        f3dm = Rhino.FileIO.File3dm.Read(file_path)
        if f3dm is None:
            return None, None, {}
        bbox_all = None
        vol_total = 0.0
        counts = {"meshes": 0, "breps": 0, "extrusions": 0}
        for obj in f3dm.Objects:
            g = obj.Geometry
            # bbox
            try:
                bb = g.GetBoundingBox(True)
            except Exception:
                bb = None
            if bb is not None:
                bbox_all = _bbox_union(bbox_all, bb)
            # hacim
            try:
                # Brep
                if isinstance(g, Rhino.Geometry.Brep):
                    counts["breps"] += 1
                    vmp = Rhino.Geometry.VolumeMassProperties.Compute(g)
                    if vmp and hasattr(vmp, "Volume") and vmp.Volume is not None:
                        vol_total += abs(float(vmp.Volume))
                    continue
                # Extrusion -> Brep
                if isinstance(g, Rhino.Geometry.Extrusion):
                    counts["extrusions"] += 1
                    try:
                        brep = g.ToBrep(True)
                    except Exception:
                        brep = None
                    if brep is not None:
                        vmp = Rhino.Geometry.VolumeMassProperties.Compute(brep)
                        if vmp and hasattr(vmp, "Volume") and vmp.Volume is not None:
                            vol_total += abs(float(vmp.Volume))
                    continue
                # Mesh
                if isinstance(g, Rhino.Geometry.Mesh):
                    counts["meshes"] += 1
                    try:
                        vmp = Rhino.Geometry.VolumeMassProperties.Compute(g)
                        if vmp and hasattr(vmp, "Volume") and vmp.Volume is not None:
                            vol_total += abs(float(vmp.Volume))
                    except Exception:
                        pass
            except Exception:
                pass
        return bbox_all, (vol_total if vol_total > 0 else None), counts
    except Exception:
        return None, None, {}


def analyze_3dm(
    file_path: str,
    density_g_cm3: Optional[float] = 10.49,
    approximate_if_needed: bool = True,
    approx_fill_ratio: float = 0.6,
    use_rhinoinside: bool = False,
) -> FileDimWeight:
    """
    Tek bir .3dm dosyası için boyut, hacim ve ağırlık hesaplar.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(file_path)

    file3dm = rhino3dm.File3dm.Read(file_path)
    if file3dm is None:
        raise RuntimeError(f"3dm dosyası okunamadı: {file_path}")

    unit_sys = file3dm.Settings.ModelUnitSystem
    scale = unit_scale_to_mm(unit_sys)

    bbox_all: Optional[rhino3dm.BoundingBox] = None
    vol_total_model_units3: float = 0.0
    breps_count = 0
    extrusions_count = 0
    meshes_count = 0
    solids_count = 0  # (kapalı Brep/Extrusion/Mesh sayısı yaklaşık)
    obj_total = 0

    for obj in file3dm.Objects:
        try:
            geom = obj.Geometry
            obj_total += 1
            # bbox
            bb = _try_get_bbox(geom)
            if bb is not None:
                bbox_all = _bbox_union(bbox_all, bb)
            # volumetrics
            v = _try_compute_volume_rhino3dm(geom)
            if isinstance(geom, rhino3dm.Brep):
                breps_count += 1
            elif isinstance(geom, rhino3dm.Extrusion):
                extrusions_count += 1
            elif isinstance(geom, rhino3dm.Mesh):
                meshes_count += 1
            if v is not None and v > 0:
                vol_total_model_units3 += abs(float(v))
                solids_count += 1
        except Exception:
            continue

    # Rhino.Inside fallback (daha sağlam hesap için, isteğe bağlı)
    used_inside = False
    inside_counts: Dict[str, int] = {}
    if use_rhinoinside and (bbox_all is None or vol_total_model_units3 <= 0):
        bb_inside, vol_inside, counts = _try_compute_with_rhinoinside(file_path)
        if bb_inside is not None:
            bbox_all = bb_inside
        if vol_inside is not None and vol_inside > 0:
            vol_total_model_units3 = vol_inside
        if counts:
            used_inside = True
            inside_counts = counts

    notes: List[str] = []
    if used_inside:
        notes.append("vol/bbox Rhino.Inside ile güçlendirildi")

    if bbox_all is None:
        # Hiç bbox bulunamadı
        bbox_x_mm = bbox_y_mm = bbox_z_mm = 0.0
    else:
        bbox_x_mm = float(abs(bbox_all.Max.X - bbox_all.Min.X) * scale)
        bbox_y_mm = float(abs(bbox_all.Max.Y - bbox_all.Min.Y) * scale)
        bbox_z_mm = float(abs(bbox_all.Max.Z - bbox_all.Min.Z) * scale)

    # length/width/height (sıralı)
    dims_sorted = sorted([bbox_x_mm, bbox_y_mm, bbox_z_mm], reverse=True)
    length_mm, width_mm, height_mm = dims_sorted[0], dims_sorted[1], dims_sorted[2]

    # Hacim (mm^3)
    volume_method = "none"
    volume_mm3: Optional[float] = None
    if vol_total_model_units3 > 0:
        volume_method = "exact"
        volume_mm3 = float(vol_total_model_units3 * (scale ** 3))
    elif approximate_if_needed and all(d > 0 for d in [bbox_x_mm, bbox_y_mm, bbox_z_mm]):
        volume_method = "approx_bbox_fill"
        bbox_vol_mm3 = bbox_x_mm * bbox_y_mm * bbox_z_mm
        volume_mm3 = float(bbox_vol_mm3 * float(approx_fill_ratio))
        notes.append(f"yaklaşık hacim (fill={approx_fill_ratio})")
    else:
        notes.append("hacim hesaplanamadı")

    # Ağırlık (g)
    weight_g: Optional[float] = None
    if volume_mm3 is not None and density_g_cm3 is not None and density_g_cm3 > 0:
        volume_cm3 = volume_mm3 / 1000.0  # 1 cm^3 = 1000 mm^3
        weight_g = float(volume_cm3 * float(density_g_cm3))
    elif volume_mm3 is not None:
        notes.append("yoğunluk belirtilmediği için ağırlık hesaplanmadı")

    # İçerik sayımları
    if used_inside and inside_counts:
        meshes_count = max(meshes_count, inside_counts.get("meshes", 0))
        breps_count = max(breps_count, inside_counts.get("breps", 0))
        extrusions_count = max(extrusions_count, inside_counts.get("extrusions", 0))

    result = FileDimWeight(
        file=file_path,
        unit_system=unit_system_to_str(unit_sys),
        bbox_x_mm=round(bbox_x_mm, 3),
        bbox_y_mm=round(bbox_y_mm, 3),
        bbox_z_mm=round(bbox_z_mm, 3),
        length_mm=round(length_mm, 3),
        width_mm=round(width_mm, 3),
        height_mm=round(height_mm, 3),
        volume_mm3=(round(volume_mm3, 3) if volume_mm3 is not None else None),
        volume_method=volume_method,
        density_g_cm3=(float(density_g_cm3) if density_g_cm3 is not None else None),
        weight_g=(round(weight_g, 3) if weight_g is not None else None),
        objects_total=obj_total,
        solids_count=solids_count,
        meshes_count=meshes_count,
        breps_count=breps_count,
        extrusions_count=extrusions_count,
        notes=", ".join(notes) if notes else "",
    )

    return result


def scan_input_paths(input_path: str) -> List[str]:
    if os.path.isdir(input_path):
        files: List[str] = []
        for root, _, filenames in os.walk(input_path):
            for name in filenames:
                if name.lower().endswith(".3dm"):
                    files.append(os.path.join(root, name))
        return sorted(files)
    if os.path.isfile(input_path) and input_path.lower().endswith(".3dm"):
        return [input_path]
    return []


def write_csv(rows: List[FileDimWeight], out_csv: str) -> None:
    fieldnames = [
        "file",
        "unit_system",
        "bbox_x_mm",
        "bbox_y_mm",
        "bbox_z_mm",
        "length_mm",
        "width_mm",
        "height_mm",
        "volume_mm3",
        "volume_method",
        "density_g_cm3",
        "weight_g",
        "objects_total",
        "solids_count",
        "meshes_count",
        "breps_count",
        "extrusions_count",
        "notes",
    ]
    os.makedirs(os.path.dirname(out_csv) or ".", exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            row = asdict(r)
            writer.writerow(row)


def export_dimensions_to_csv(
    source_path: str,
    csv_path: Optional[str] = None,
    density: Optional[float] = None,
    density_preset: Optional[str] = "silver_925",
    approx_fill: float = 0.6,
    no_approx: bool = False,
    use_rhinoinside: bool = False,
) -> str:
    """
    Verilen klasördeki veya tek dosyadaki tüm .3dm dosyalarını tarar ve ölçü/hacim/ağırlık
    sonuçlarını bir CSV dosyasına yazar. CSV yolunu döndürür.

    Parametreler:
    - source_path: Klasör veya tek .3dm dosyası
    - csv_path: Çıkış CSV dosyası (None ise varsayılan: source yanında dimensions_weights.csv)
    - density: g/cm^3 cinsinden yoğunluk (None ise preset kullanılır)
    - density_preset: "silver_925", "gold_18k" vb. (None ise kullanılmaz)
    - approx_fill: Yaklaşık hacim doluluk oranı (0-1)
    - no_approx: True ise yaklaşımı kapatır
    - use_rhinoinside: True ise Rhino.Inside ile daha sağlam hacim denemesi
    """
    # Yoğunluk belirle
    dens: Optional[float] = DENSITY_PRESETS.get("silver_925")
    if density_preset:
        dens = DENSITY_PRESETS.get(density_preset, dens)
    if density is not None:
        dens = float(density)

    files = scan_input_paths(source_path)
    if not files:
        raise FileNotFoundError("Hiç .3dm bulunamadı.")

    results: List[FileDimWeight] = []
    for fp in files:
        res = analyze_3dm(
            fp,
            density_g_cm3=dens,
            approximate_if_needed=(not no_approx),
            approx_fill_ratio=float(approx_fill),
            use_rhinoinside=bool(use_rhinoinside),
        )
        results.append(res)

    out_csv = csv_path
    if out_csv is None:
        base = source_path if os.path.isdir(source_path) else os.path.dirname(source_path) or "."
        out_csv = os.path.join(base, "dimensions_weights.csv")

    write_csv(results, out_csv)
    return out_csv


def _parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="3DM boyut/hacim/ağırlık hesaplayıcı")
    p.add_argument("--input", required=True, help="3dm dosyası veya klasör yolu")
    p.add_argument("--csv", default=None, help="Çıktı CSV yolu (varsayılan: input yanında otomatik)")
    p.add_argument("--density", type=float, default=None, help="Yoğunluk (g/cm^3)")
    p.add_argument("--density-preset", choices=sorted(DENSITY_PRESETS.keys()), help="Hazır yoğunluk")
    p.add_argument("--approx-fill", type=float, default=0.6, help="Yaklaşık hacim doluluk oranı (0-1)")
    p.add_argument("--no-approx", action="store_true", help="Yaklaşık hacmi kapat (sadece kesin hacim)")
    p.add_argument("--use-rhinoinside", action="store_true", help="Rhino.Inside ile daha sağlam hesap dene")
    return p.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = _parse_args(argv)

    # Varsayılan: 925 ayar gümüş (mücevher için yaygın)
    density: Optional[float] = DENSITY_PRESETS.get("silver_925")
    if args.density_preset:
        density = DENSITY_PRESETS.get(args.density_preset)
    if args.density is not None:
        density = float(args.density)

    files = scan_input_paths(args.input)
    if not files:
        print("Hiç .3dm bulunamadı.")
        return 2

    results: List[FileDimWeight] = []
    for fp in files:
        try:
            res = analyze_3dm(
                fp,
                density_g_cm3=density,
                approximate_if_needed=(not args.no_approx),
                approx_fill_ratio=float(args.approx_fill),
                use_rhinoinside=bool(args.use_rhinoinside),
            )
            results.append(res)
            print(f"[OK] {os.path.basename(fp)} | LxWxH(mm): {res.length_mm} x {res.width_mm} x {res.height_mm}"
                  f" | V(mm^3): {res.volume_mm3} ({res.volume_method})"
                  f" | W(g): {res.weight_g}")
        except Exception as e:
            print(f"[ERR] {os.path.basename(fp)}: {e}")

    # CSV yolu
    out_csv = args.csv
    if out_csv is None:
        base = args.input if os.path.isdir(args.input) else os.path.dirname(args.input) or "."
        out_csv = os.path.join(base, "dimensions_weights.csv")

    write_csv(results, out_csv)
    print(f"\nCSV kaydedildi: {out_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())


